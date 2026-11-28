"""Extrai sinais de uma frase em português (léxico + negação + ruído)."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

from .lexico import EXEMPLOS_FRASE, NEGACOES, SUJEITOS_IGNORADOS, pares_lexico

# Palavras que não mudam o sinal — podem ficar entre tokens da expressão.
FILLERS = {
    "esta",
    "estar",
    "estou",
    "fiquei",
    "fica",
    "ficar",
    "ficou",
    "ficando",
    "ficam",
    "ta",
    "to",
    "bem",
    "muito",
    "mais",
    "menos",
    "meio",
    "quase",
    "tipo",
    "agora",
    "hoje",
    "ontem",
    "ainda",
    "ja",
    "sempre",
    "vezes",
    "quando",
    "enquanto",
    "depois",
    "antes",
    "parece",
    "acho",
    "que",
    "pra",
    "pro",
    "para",
    "com",
    "por",
    "pelo",
    "pela",
    "nos",
    "nas",
    "num",
    "numa",
    "meu",
    "minha",
    "dele",
    "dela",
    "voce",
    "eu",
    "ele",
    "ela",
    "ai",
    "la",
    "aqui",
    "ali",
    "so",
    "apenas",
    "tambem",
    "mesmo",
    "assim",
    "entao",
    "dai",
    "faz",
    "fazendo",
    "feito",
    "sendo",
    "foi",
    "era",
    "ser",
    "tem",
    "tendo",
    "tinha",
    "havia",
    "ha",
    "houve",
    "vai",
    "vou",
    "indo",
    "veio",
    "vindo",
    "deu",
    "dar",
    "dando",
    "um",
    "uma",
    "uns",
    "umas",
    "o",
    "a",
    "os",
    "as",
    "de",
    "do",
    "da",
    "dos",
    "das",
}

SUBSTITUICOES = (
    (r"\bpq\b", "porque"),
    (r"\btc\b", "tec"),
    (r"\bvc\b", "voce"),
    (r"\bneh\b", " "),
    (r"\bne\b", " "),
)


@dataclass
class SinalReconhecido:
    id: str
    valor: str  # presente | ausente
    trecho: str


@dataclass
class Extracao:
    reconhecidos: List[SinalReconhecido] = field(default_factory=list)
    nao_reconhecido: List[str] = field(default_factory=list)

    @property
    def presentes(self) -> List[str]:
        return [s.id for s in self.reconhecidos if s.valor == "presente"]

    @property
    def ausentes(self) -> List[str]:
        return [s.id for s in self.reconhecidos if s.valor == "ausente"]


def _sem_acento(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _normalizar(texto: str) -> str:
    t = texto.lower().strip()
    t = t.replace("\n", " ")
    t = re.sub(r"[.!?]+", " , ", t)
    t = re.sub(r"[;:]+", " ", t)
    t = _sem_acento(t)
    for padrao, repo in SUBSTITUICOES:
        t = re.sub(padrao, repo, t)
    t = re.sub(r"[^\w\s,\-]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _remover_sujeitos(texto: str) -> str:
    t = f" {texto} "
    for sujeito in sorted(SUJEITOS_IGNORADOS, key=len, reverse=True):
        t = re.sub(rf"\b{re.escape(_sem_acento(sujeito))}\b", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _tokens_texto(texto: str) -> List[str]:
    return re.findall(r"[a-z0-9\-]+|,", texto)


def _tokens_chave(expressao: str) -> List[str]:
    """Tokens da expressão do léxico, sem fillers (mantém nao/sem)."""
    neg = {_sem_acento(n) for n in NEGACOES}
    toks = re.findall(r"[a-z0-9\-]+", _normalizar(expressao))
    out: List[str] = []
    for t in toks:
        if t in FILLERS and t not in neg:
            continue
        out.append(t)
    return out


def _lexico_ordenado() -> List[Tuple[str, List[str], str]]:
    pares: List[Tuple[str, List[str], str]] = []
    vistos = set()
    for expressao, sinal_id in pares_lexico():
        toks = tuple(_tokens_chave(expressao))
        if not toks or toks in vistos:
            continue
        vistos.add(toks)
        pares.append((expressao, list(toks), sinal_id))
    pares.sort(
        key=lambda x: (len(x[1]), sum(len(t) for t in x[1])),
        reverse=True,
    )
    return pares


_NEG_SA = {_sem_acento(n) for n in NEGACOES}
_SEP = {",", "e", "mas", "porem"}


def _trecho_bounds(tokens: Sequence[str], idx: int) -> Tuple[int, int]:
    esquerda = 0
    for i in range(idx):
        if tokens[i] in _SEP:
            esquerda = i + 1
    direita = len(tokens)
    for i in range(idx + 1, len(tokens)):
        if tokens[i] in _SEP:
            direita = i
            break
    return esquerda, direita


def _negado_antes(tokens: Sequence[str], inicio: int, chave: Sequence[str]) -> bool:
    if chave and (chave[0] in {"nao", "sem"} or ("nao" in chave and chave[0] != "nao")):
        # expressão já carrega negação interna (gira mas nao pega) ou começa com nao/sem
        if "nao" in chave and chave[0] != "nao" and chave[0] != "sem":
            return False
        if chave[0] in {"nao", "sem"}:
            return False
    ini, _ = _trecho_bounds(tokens, inicio)
    return any(t in _NEG_SA for t in tokens[ini:inicio])


def _encontrar_sequencia(
    tokens: Sequence[str],
    chave: Sequence[str],
    ocupado: Sequence[bool],
    max_gap: int = 3,
) -> Optional[Tuple[int, int]]:
    """Subsequência ordenada com gaps de filler/ruído curto entre tokens da chave."""
    if not chave:
        return None
    n = len(tokens)

    for start in range(n):
        if ocupado[start] or tokens[start] != chave[0]:
            continue

        pos = start + 1
        fim = start
        ok = True
        for k in range(1, len(chave)):
            alvo = chave[k]
            gap = 0
            achou = False
            while pos < n:
                if ocupado[pos]:
                    break
                # vírgula separa frases; "e"/"mas" podem ficar no meio da expressão
                if tokens[pos] == ",":
                    break
                if tokens[pos] == alvo:
                    fim = pos
                    pos += 1
                    achou = True
                    break
                if tokens[pos] in _NEG_SA and alvo not in _NEG_SA:
                    break
                # gap permitido (fillers, conjunções, ruído curto)
                if (
                    tokens[pos] in FILLERS
                    or tokens[pos] in {"e", "mas", "porem"}
                    or len(tokens[pos]) <= 3
                ):
                    gap += 1
                else:
                    gap += 2
                if gap > max_gap:
                    break
                pos += 1
            if not achou:
                ok = False
                break
        if ok:
            return start, fim + 1
    return None


def extrair(texto: str) -> Extracao:
    if not texto or not texto.strip():
        return Extracao()

    normalizado = _remover_sujeitos(_normalizar(texto))
    if not normalizado:
        return Extracao()

    tokens = _tokens_texto(normalizado)
    if not tokens:
        return Extracao()

    ocupado = [False] * len(tokens)
    reconhecidos: List[SinalReconhecido] = []
    usados: set = set()
    lexico = _lexico_ordenado()

    while True:
        melhor = None  # (score, start, end, id, valor, trecho)
        for original, chave_toks, sinal_id in lexico:
            if sinal_id in usados:
                continue
            achado = _encontrar_sequencia(tokens, chave_toks, ocupado)
            if not achado:
                continue
            start, end = achado
            valor = (
                "ausente"
                if _negado_antes(tokens, start, chave_toks)
                else "presente"
            )
            score = (len(chave_toks), sum(len(t) for t in chave_toks))
            cand = (score, start, end, sinal_id, valor, original)
            if melhor is None or cand[0] > melhor[0] or (
                cand[0] == melhor[0] and cand[1] < melhor[1]
            ):
                melhor = cand

        if melhor is None:
            break

        _, start, end, sinal_id, valor, original = melhor
        usados.add(sinal_id)
        for i in range(start, end):
            ocupado[i] = True
        reconhecidos.append(
            SinalReconhecido(id=sinal_id, valor=valor, trecho=original)
        )

    return Extracao(
        reconhecidos=reconhecidos,
        nao_reconhecido=_nao_reconhecidos(tokens, ocupado),
    )


def _nao_reconhecidos(tokens: Sequence[str], ocupado: Sequence[bool]) -> List[str]:
    partes: List[str] = []
    buf: List[str] = []
    for i, tok in enumerate(tokens):
        if ocupado[i] or tok == ",":
            frag = " ".join(buf).strip()
            if frag and not _ruido(frag):
                partes.append(frag)
            buf = []
            continue
        buf.append(tok)
    frag = " ".join(buf).strip()
    if frag and not _ruido(frag):
        partes.append(frag)
    return partes


def _ruido(frag: str) -> bool:
    f_sa = _sem_acento(frag.strip().lower())
    if len(f_sa) <= 2:
        return True
    if re.fullmatch(r"(nao\s+)?acendeu(\s+a)?", f_sa):
        return True
    toks = re.findall(r"[a-z0-9\-]+", f_sa)
    uteis = [
        t
        for t in toks
        if t not in FILLERS
        and t not in _NEG_SA
        and t not in {"acendeu", "forte", "e"}
    ]
    if not uteis:
        return True
    resto = " ".join(uteis)
    for s in SUJEITOS_IGNORADOS:
        resto = resto.replace(_sem_acento(s), " ")
    resto = re.sub(r"\s+", " ", resto).strip()
    return len(resto) <= 2


def exemplos() -> List[str]:
    return list(EXEMPLOS_FRASE)
