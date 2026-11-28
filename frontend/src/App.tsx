import { useEffect, useRef, useState } from "react";
import {
  criarSessao,
  enviarSinal,
  enviarTexto,
  removerSinal,
  verificarSaude,
} from "./api";
import { Conversa } from "./componentes/Conversa";
import { Painel } from "./componentes/Painel";
import type { MensagemChat, RespostaSessao, ValorSinal } from "./tipos";

let seq = 0;
function idMsg() {
  seq += 1;
  return `m-${seq}`;
}

export default function App() {
  const [sessaoId, setSessaoId] = useState<string | null>(null);
  const [resposta, setResposta] = useState<RespostaSessao | null>(null);
  const [mensagens, setMensagens] = useState<MensagemChat[]>([]);
  const [rascunho, setRascunho] = useState("");
  const [servidorOk, setServidorOk] = useState(false);
  const [erroInicio, setErroInicio] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [erroAcao, setErroAcao] = useState<string | null>(null);

  /** Incrementa a cada nova sessão; respostas antigas são descartadas. */
  const geracaoRef = useRef(0);
  const sessaoIdRef = useRef<string | null>(null);

  function limparDialogo() {
    setMensagens([]);
    setResposta(null);
    setRascunho("");
    setErroAcao(null);
    setEnviando(false);
  }

  async function iniciarSessao(opcoes?: { silencioso?: boolean }) {
    const geracao = ++geracaoRef.current;
    limparDialogo();
    setSessaoId(null);
    sessaoIdRef.current = null;

    try {
      const saude = await verificarSaude();
      if (geracao !== geracaoRef.current) return;

      if (saude.api !== "ok" || saude.prolog !== "ok") {
        setServidorOk(false);
        setErroInicio("Servidor indisponível (API ou Prolog).");
        setMensagens([
          {
            id: idMsg(),
            autor: "sistema",
            texto: "Servidor indisponível. Suba a API em :8000 e tente de novo.",
          },
        ]);
        return;
      }

      const sessao = await criarSessao();
      if (geracao !== geracaoRef.current) return;

      sessaoIdRef.current = sessao.id;
      setSessaoId(sessao.id);
      setServidorOk(true);
      setErroInicio(null);
      setMensagens([
        {
          id: idMsg(),
          autor: "sistema",
          texto: opcoes?.silencioso
            ? "Nova sessão. Descreva o problema ou escolha um eixo abaixo."
            : "Descreva o problema da Harley ou escolha um eixo para começar. A conclusão vem das regras.",
        },
      ]);
    } catch {
      if (geracao !== geracaoRef.current) return;
      setServidorOk(false);
      setErroInicio("Não foi possível falar com a API.");
      setMensagens([
        {
          id: idMsg(),
          autor: "sistema",
          texto: "Servidor indisponível. Suba a API (`uvicorn` na porta 8000) e recarregue a página.",
        },
      ]);
    }
  }

  useEffect(() => {
    void iniciarSessao();
  }, []);

  function aplicarResposta(
    geracao: number,
    sessaoDaResposta: string,
    proxima: RespostaSessao,
    textoUsuario?: string,
  ) {
    if (geracao !== geracaoRef.current) return;
    if (sessaoIdRef.current !== sessaoDaResposta) return;

    setResposta(proxima);
    setErroAcao(null);
    setMensagens((prev) => {
      const extras: MensagemChat[] = [];
      if (textoUsuario) {
        extras.push({ id: idMsg(), autor: "usuario", texto: textoUsuario });
      }
      extras.push({ id: idMsg(), autor: "sistema", texto: proxima.mensagem });
      return [...prev, ...extras];
    });
  }

  async function onEnviarTexto(texto: string) {
    const sid = sessaoIdRef.current;
    const geracao = geracaoRef.current;
    if (!sid || !servidorOk) return;
    setEnviando(true);
    setRascunho("");
    try {
      const proxima = await enviarTexto(sid, texto);
      aplicarResposta(geracao, sid, proxima, texto);
    } catch (e) {
      if (geracao === geracaoRef.current) {
        setErroAcao(e instanceof Error ? e.message : "Falha ao enviar.");
      }
    } finally {
      if (geracao === geracaoRef.current) setEnviando(false);
    }
  }

  async function onResponder(valor: ValorSinal) {
    const sid = sessaoIdRef.current;
    const geracao = geracaoRef.current;
    if (!sid || !servidorOk || !resposta?.pergunta) return;
    const pergunta = resposta.pergunta;
    setEnviando(true);
    try {
      const proxima = await enviarSinal(sid, pergunta.id, valor);
      const rotulo = valor === "presente" ? "Sim" : "Não";
      aplicarResposta(
        geracao,
        sid,
        proxima,
        `${rotulo} — ${pergunta.texto}`,
      );
    } catch (e) {
      if (geracao === geracaoRef.current) {
        setErroAcao(e instanceof Error ? e.message : "Falha ao responder.");
      }
    } finally {
      if (geracao === geracaoRef.current) setEnviando(false);
    }
  }

  async function onRemoverSinal(sinalId: string) {
    const sid = sessaoIdRef.current;
    const geracao = geracaoRef.current;
    if (!sid || !servidorOk) return;
    setEnviando(true);
    try {
      const proxima = await removerSinal(sid, sinalId);
      aplicarResposta(geracao, sid, proxima);
    } catch (e) {
      if (geracao === geracaoRef.current) {
        setErroAcao(e instanceof Error ? e.message : "Falha ao remover sinal.");
      }
    } finally {
      if (geracao === geracaoRef.current) setEnviando(false);
    }
  }

  const desabilitado = !servidorOk;
  const vazia =
    (resposta?.sinais.length ?? 0) === 0 &&
    mensagens.filter((m) => m.autor === "usuario").length === 0;

  return (
    <div className="app">
      <header className="cabecalho">
        <div>
          <h1>DiagHarley</h1>
          <p>A conclusão vem das regras. A frase só indica os sinais.</p>
        </div>
        <div className="cabecalho-acoes">
          {erroInicio && <p className="status-erro">{erroInicio}</p>}
          <button
            type="button"
            className="botao-secundario"
            onClick={() => void iniciarSessao({ silencioso: true })}
          >
            Nova sessão
          </button>
        </div>
      </header>

      <main className="layout">
        <Conversa
          key={sessaoId ?? `g-${geracaoRef.current}`}
          mensagens={mensagens}
          pergunta={resposta?.pergunta ?? null}
          naoReconhecido={resposta?.nao_reconhecido ?? []}
          rascunho={rascunho}
          onRascunhoChange={setRascunho}
          desabilitado={desabilitado}
          enviando={enviando}
          vazia={vazia}
          onEnviarTexto={onEnviarTexto}
          onResponder={onResponder}
        />
        <Painel
          resposta={resposta}
          desabilitado={desabilitado || enviando}
          onRemoverSinal={onRemoverSinal}
        />
      </main>

      {erroAcao && <p className="toast-erro">{erroAcao}</p>}
    </div>
  );
}
