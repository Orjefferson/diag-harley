import { Balao } from "./Balao";
import { Campo } from "./Campo";
import { EstadoVazio } from "./EstadoVazio";
import type { MensagemChat, Pergunta } from "../tipos";

interface Props {
  mensagens: MensagemChat[];
  pergunta: Pergunta | null;
  naoReconhecido: string[];
  rascunho: string;
  onRascunhoChange: (valor: string) => void;
  desabilitado: boolean;
  enviando: boolean;
  vazia: boolean;
  onEnviarTexto: (texto: string) => void;
  onResponder: (valor: "presente" | "ausente") => void;
}

export function Conversa({
  mensagens,
  pergunta,
  naoReconhecido,
  rascunho,
  onRascunhoChange,
  desabilitado,
  enviando,
  vazia,
  onEnviarTexto,
  onResponder,
}: Props) {
  return (
    <section className="conversa">
      <div className="conversa-mensagens">
        {mensagens.map((m) => (
          <Balao key={m.id} autor={m.autor} texto={m.texto} />
        ))}

        {vazia && !desabilitado && (
          <EstadoVazio
            onEscolherSugestao={onRascunhoChange}
            desabilitado={enviando}
          />
        )}
      </div>

      {naoReconhecido.length > 0 && (
        <p className="nao-reconhecido">
          Não usei esta parte: {naoReconhecido.join("; ")}
        </p>
      )}

      {pergunta && !desabilitado && (
        <div className="pergunta-sim-nao">
          <p>{pergunta.texto}</p>
          <div className="pergunta-acoes">
            <button
              type="button"
              onClick={() => onResponder("presente")}
              disabled={enviando}
            >
              Sim
            </button>
            <button
              type="button"
              className="secundario"
              onClick={() => onResponder("ausente")}
              disabled={enviando}
            >
              Não
            </button>
          </div>
        </div>
      )}

      <Campo
        valor={rascunho}
        onChange={onRascunhoChange}
        desabilitado={desabilitado}
        enviando={enviando}
        onEnviar={onEnviarTexto}
      />
    </section>
  );
}
