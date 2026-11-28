import { FormEvent } from "react";

interface Props {
  valor: string;
  onChange: (valor: string) => void;
  desabilitado: boolean;
  enviando: boolean;
  onEnviar: (texto: string) => void;
}

export function Campo({
  valor,
  onChange,
  desabilitado,
  enviando,
  onEnviar,
}: Props) {
  function submeter(e: FormEvent) {
    e.preventDefault();
    const limpo = valor.trim();
    if (!limpo || desabilitado || enviando) return;
    onEnviar(limpo);
  }

  return (
    <form className="campo" onSubmit={submeter}>
      <input
        type="text"
        value={valor}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Descreva o que a Harley está fazendo…"
        disabled={desabilitado || enviando}
        aria-label="Mensagem"
      />
      <button type="submit" disabled={desabilitado || enviando || !valor.trim()}>
        {enviando ? "…" : "Enviar"}
      </button>
    </form>
  );
}
