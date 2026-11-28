"""API DiagHarley — interface do sistema especialista (FastAPI)."""

from __future__ import annotations

import logging
from typing import List, Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, model_validator

from app.nlu.extrator import Extracao, exemplos, extrair
from app.nlu.lexico import rotulo_curto
from app.prolog.motor import Hipotese, MotorProlog, ResultadoProlog
from app.sessao import RepositorioSessoes, Sessao

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("diagharley")

app = FastAPI(title="DiagHarley", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

motor = MotorProlog()
sessoes = RepositorioSessoes()

# rótulos curtos a partir das perguntas do Prolog
_ROTULOS: dict[str, str] = {}
for sid, pergunta in motor.perguntas.items():
    rotulo = pergunta.rstrip("?").strip()
    if len(rotulo) > 60:
        rotulo = rotulo[:57] + "..."
    _ROTULOS[sid] = rotulo


# --- modelos ---------------------------------------------------------------


class MensagemIn(BaseModel):
    texto: Optional[str] = None
    sinal: Optional[str] = None
    valor: Optional[Literal["presente", "ausente"]] = None

    @model_validator(mode="after")
    def validar_corpo(self) -> "MensagemIn":
        tem_texto = bool(self.texto and self.texto.strip())
        tem_sinal = bool(self.sinal)
        if tem_texto and tem_sinal:
            raise ValueError("Envie texto ou sinal, não os dois.")
        if not tem_texto and not tem_sinal:
            raise ValueError("Informe texto ou sinal+valor.")
        if tem_sinal and self.valor is None:
            raise ValueError("sinal exige valor presente ou ausente.")
        return self


class ReconhecidoOut(BaseModel):
    id: str
    valor: str
    trecho: str


class SinalOut(BaseModel):
    id: str
    valor: str
    rotulo: str


class HipoteseOut(BaseModel):
    id: str
    nome: str
    gravidade: str
    confianca: float
    situacao: str
    explicacao: List[str]
    verificacoes: List[str]


class PerguntaOut(BaseModel):
    id: str
    texto: str


class RespostaSessao(BaseModel):
    estado: str
    reconhecidos: List[ReconhecidoOut] = Field(default_factory=list)
    nao_reconhecido: List[str] = Field(default_factory=list)
    sinais: List[SinalOut] = Field(default_factory=list)
    hipoteses: List[HipoteseOut] = Field(default_factory=list)
    pergunta: Optional[PerguntaOut] = None
    mensagem: str = ""


# --- helpers ---------------------------------------------------------------


def _exige_prolog() -> None:
    if not motor.disponivel:
        raise HTTPException(
            status_code=503,
            detail="Base de conhecimento indisponível.",
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(_request, exc: HTTPException):
    if exc.status_code == 503:
        return JSONResponse(
            status_code=503,
            content={"detalhe": str(exc.detail)},
        )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


def _obter_sessao(sessao_id: str) -> Sessao:
    sessao = sessoes.obter(sessao_id)
    if sessao is None:
        raise HTTPException(status_code=404, detail="Sessão não encontrada.")
    return sessao


def _rotulo(sinal_id: str) -> str:
    return _ROTULOS.get(sinal_id, rotulo_curto(sinal_id))


def _trecho_legivel(item: ReconhecidoOut) -> str:
    """Evita mostrar id técnico (ex.: clique_rapido) no balão."""
    if item.trecho and item.trecho != item.id:
        return item.trecho
    return rotulo_curto(item.id)


def _sinais_out(sessao: Sessao) -> List[SinalOut]:
    return [
        SinalOut(id=sid, valor=valor, rotulo=_rotulo(sid))
        for sid, valor in sorted(sessao.sinais.items())
    ]


def _hipoteses_out(resultado: ResultadoProlog) -> List[HipoteseOut]:
    return [
        HipoteseOut(
            id=h.id,
            nome=h.nome,
            gravidade=h.gravidade,
            confianca=h.confianca,
            situacao=h.situacao,
            explicacao=h.explicacao,
            verificacoes=h.verificacoes,
        )
        for h in resultado.hipoteses
    ]


def _decidir_estado(
    sessao: Sessao, resultado: ResultadoProlog
) -> tuple[str, Optional[PerguntaOut]]:
    """Aplica as regras da seção 8 da especificação."""
    hipoteses = resultado.hipoteses
    fechada = next((h for h in hipoteses if h.situacao == "fechada"), None)
    if fechada is not None:
        return "diagnosticado", None

    pergunta_id = resultado.proxima_pergunta
    if pergunta_id and sessao.pode_perguntar():
        texto = motor.pergunta_de(pergunta_id) or pergunta_id
        sessao.registrar_pergunta()
        return "perguntando", PerguntaOut(id=pergunta_id, texto=texto)

    melhor = hipoteses[0].confianca if hipoteses else 0.0
    if melhor < 0.35 and not pergunta_id:
        return "inconclusivo", None
    if melhor < 0.35 and pergunta_id and not sessao.pode_perguntar():
        return "inconclusivo", None

    return "coletando", None


def _mensagem(
    estado: str,
    reconhecidos: List[ReconhecidoOut],
    hipoteses: List[Hipotese],
    pergunta: Optional[PerguntaOut],
    extracao_vazia: bool,
) -> str:
    if extracao_vazia:
        exemplos_txt = " · ".join(exemplos()[:3])
        return (
            "Não reconheci sinais nesta frase. "
            f"Tente algo como: {exemplos_txt}"
        )

    partes = []
    presentes = [r for r in reconhecidos if r.valor == "presente"]
    ausentes = [r for r in reconhecidos if r.valor == "ausente"]
    if presentes:
        nomes = ", ".join(_trecho_legivel(r) for r in presentes)
        partes.append(f"Entendi: {nomes}.")
    if ausentes:
        nomes = ", ".join(_trecho_legivel(r) for r in ausentes)
        partes.append(f"Marquei como ausente: {nomes}.")

    if estado == "diagnosticado" and hipoteses:
        h = hipoteses[0]
        partes.append(
            f"Diagnóstico: {h.nome} (confiança {h.confianca:.0%})."
        )
        if h.gravidade == "alta":
            partes.append("Atenção: pare a moto antes de seguir as verificações.")
    elif estado == "perguntando" and pergunta:
        partes.append(pergunta.texto)
    elif estado == "inconclusivo":
        partes.append(
            "Ainda não há evidência suficiente para um diagnóstico. "
            "Descreva outro sinal que você observa."
        )
    else:
        if hipoteses:
            nomes = ", ".join(h.nome for h in hipoteses[:2])
            partes.append(
                f"Hipóteses em aberto: {nomes}. Pode descrever mais algum sinal?"
            )
        else:
            partes.append("Pode descrever o que a Harley está fazendo?")

    return " ".join(partes)


def _avaliar(
    sessao: Sessao,
    *,
    reconhecidos: List[ReconhecidoOut],
    nao_reconhecido: List[str],
    frase_log: str,
    extracao_vazia: bool,
) -> RespostaSessao:
    presentes, ausentes = sessao.listas()

    log.info("frase = %s", frase_log)
    log.info("sinais = presentes:%s ausentes:%s", presentes, ausentes)
    log.info(
        "prolog = diagnosticar(%s, %s, Hipoteses, Pergunta)",
        presentes,
        ausentes,
    )

    if not presentes and not ausentes:
        # nada acumulado na sessão: não chama o cérebro com listas vazias úteis
        resposta = RespostaSessao(
            estado="coletando",
            reconhecidos=reconhecidos,
            nao_reconhecido=nao_reconhecido,
            sinais=_sinais_out(sessao),
            hipoteses=[],
            pergunta=None,
            mensagem=_mensagem("coletando", reconhecidos, [], None, True),
        )
        sessao.estado = resposta.estado
        sessao.ultimo = resposta.model_dump()
        log.info("resposta = estado:coletando melhor:nenhum pergunta:nenhuma")
        return resposta

    resultado = motor.diagnosticar(presentes, ausentes)
    estado, pergunta = _decidir_estado(sessao, resultado)
    # se diagnosticado/inconclusivo, pergunta deve ser null
    if estado in {"diagnosticado", "inconclusivo"}:
        pergunta = None

    hipoteses_out = _hipoteses_out(resultado)
    mensagem = _mensagem(
        estado,
        reconhecidos,
        resultado.hipoteses,
        pergunta,
        extracao_vazia=False,
    )

    melhor = resultado.hipoteses[0].id if resultado.hipoteses else "nenhum"
    perg = pergunta.id if pergunta else "nenhuma"
    log.info(
        "resposta = estado:%s melhor:%s pergunta:%s",
        estado,
        melhor,
        perg,
    )

    resposta = RespostaSessao(
        estado=estado,
        reconhecidos=reconhecidos,
        nao_reconhecido=nao_reconhecido,
        sinais=_sinais_out(sessao),
        hipoteses=hipoteses_out,
        pergunta=pergunta,
        mensagem=mensagem,
    )
    sessao.estado = estado
    sessao.ultimo = resposta.model_dump()
    return resposta


def _reconhecidos_de_extracao(ext: Extracao) -> List[ReconhecidoOut]:
    return [
        ReconhecidoOut(id=s.id, valor=s.valor, trecho=s.trecho)
        for s in ext.reconhecidos
    ]


# --- rotas -----------------------------------------------------------------


@app.get("/saude")
def saude() -> dict:
    info = motor.saude()
    return {
        "api": "ok",
        "prolog": info["prolog"],
        "base": info["base"],
    }


@app.post("/sessoes", status_code=201)
def criar_sessao() -> dict:
    sessao = sessoes.criar()
    return {"id": sessao.id, "estado": sessao.estado}


@app.get("/sessoes/{sessao_id}", response_model=RespostaSessao)
def obter_sessao(sessao_id: str) -> RespostaSessao:
    sessao = _obter_sessao(sessao_id)
    if sessao.ultimo is None:
        return RespostaSessao(
            estado=sessao.estado,
            sinais=_sinais_out(sessao),
            mensagem="Sessão criada. Descreva o que a Harley está fazendo.",
        )
    return RespostaSessao(**sessao.ultimo)


@app.post("/sessoes/{sessao_id}/mensagens", response_model=RespostaSessao)
def enviar_mensagem(sessao_id: str, corpo: MensagemIn) -> RespostaSessao:
    _exige_prolog()
    sessao = _obter_sessao(sessao_id)

    if corpo.texto and corpo.texto.strip():
        frase = corpo.texto.strip()
        ext = extrair(frase)
        reconhecidos = _reconhecidos_de_extracao(ext)
        if not ext.reconhecidos:
            # sessão não muda de estado (spec §9)
            log.info("frase = %s", frase)
            log.info("sinais = presentes:[] ausentes:[]")
            log.info("prolog = (não consultado — nenhum sinal reconhecido)")
            log.info(
                "resposta = estado:%s melhor:nenhum pergunta:nenhuma",
                sessao.estado,
            )
            if sessao.ultimo is not None:
                base = RespostaSessao(**sessao.ultimo)
                base.reconhecidos = []
                base.nao_reconhecido = ext.nao_reconhecido or [frase]
                base.mensagem = _mensagem("coletando", [], [], None, True)
                sessao.ultimo = base.model_dump()
                return base
            resposta = RespostaSessao(
                estado=sessao.estado,
                reconhecidos=[],
                nao_reconhecido=ext.nao_reconhecido or [frase],
                sinais=_sinais_out(sessao),
                mensagem=_mensagem("coletando", [], [], None, True),
            )
            sessao.ultimo = resposta.model_dump()
            return resposta

        sessao.fundir(ext.presentes, ext.ausentes)
        return _avaliar(
            sessao,
            reconhecidos=reconhecidos,
            nao_reconhecido=ext.nao_reconhecido,
            frase_log=frase,
            extracao_vazia=False,
        )

    # resposta Sim/Não a uma pergunta
    assert corpo.sinal and corpo.valor
    sessao.definir_sinal(corpo.sinal, corpo.valor)
    reconhecidos = [
        ReconhecidoOut(
            id=corpo.sinal,
            valor=corpo.valor,
            trecho=rotulo_curto(corpo.sinal),
        )
    ]
    return _avaliar(
        sessao,
        reconhecidos=reconhecidos,
        nao_reconhecido=[],
        frase_log=f"sinal={corpo.sinal} valor={corpo.valor}",
        extracao_vazia=False,
    )


@app.delete(
    "/sessoes/{sessao_id}/sinais/{sinal_id}",
    response_model=RespostaSessao,
)
def remover_sinal(sessao_id: str, sinal_id: str) -> RespostaSessao:
    _exige_prolog()
    sessao = _obter_sessao(sessao_id)
    if not sessao.remover_sinal(sinal_id):
        raise HTTPException(status_code=404, detail="Sinal não está na sessão.")
    return _avaliar(
        sessao,
        reconhecidos=[],
        nao_reconhecido=[],
        frase_log=f"removeu={sinal_id}",
        extracao_vazia=False,
    )
