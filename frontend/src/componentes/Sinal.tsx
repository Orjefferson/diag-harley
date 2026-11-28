import type { Sinal as SinalTipo } from "../tipos";

interface Props {
  sinal: SinalTipo;
  onRemover: (id: string) => void;
  desabilitado: boolean;
}

export function Sinal({ sinal, onRemover, desabilitado }: Props) {
  return (
    <li className={`sinal sinal-${sinal.valor}`}>
      <div>
        <strong>{sinal.rotulo}</strong>
        <span className="sinal-valor">{sinal.valor}</span>
      </div>
      <button
        type="button"
        className="link"
        onClick={() => onRemover(sinal.id)}
        disabled={desabilitado}
        aria-label={`Remover ${sinal.id}`}
      >
        remover
      </button>
    </li>
  );
}
