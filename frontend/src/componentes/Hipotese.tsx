import type { Hipotese as HipoteseTipo } from "../tipos";

interface Props {
  hipotese: HipoteseTipo;
  destaque?: boolean;
}

export function Hipotese({ hipotese, destaque = false }: Props) {
  const pct = Math.round(hipotese.confianca * 100);

  return (
    <li className={`hipotese ${destaque ? "hipotese-destaque" : ""}`}>
      <div className="hipotese-cabecalho">
        <strong>{hipotese.nome}</strong>
        <span className="hipotese-meta">
          {pct}% · {hipotese.situacao}
        </span>
      </div>
      <div className="barra" aria-hidden="true">
        <div className="barra-preenchimento" style={{ width: `${pct}%` }} />
      </div>
    </li>
  );
}
