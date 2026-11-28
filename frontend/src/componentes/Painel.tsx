import { Diagnostico } from "./Diagnostico";
import { Hipotese } from "./Hipotese";
import { Sinal } from "./Sinal";
import type { RespostaSessao } from "../tipos";

interface Props {
  resposta: RespostaSessao | null;
  desabilitado: boolean;
  onRemoverSinal: (id: string) => void;
}

export function Painel({ resposta, desabilitado, onRemoverSinal }: Props) {
  const sinais = resposta?.sinais ?? [];
  const hipoteses = resposta?.hipoteses ?? [];
  const fechada =
    resposta?.estado === "diagnosticado"
      ? hipoteses.find((h) => h.situacao === "fechada") ?? hipoteses[0]
      : undefined;

  return (
    <aside className="painel">
      <h2>Raciocínio</h2>
      <p className="painel-estado">
        Estado: <strong>{resposta?.estado ?? "—"}</strong>
      </p>

      <section>
        <h3>Sinais</h3>
        {sinais.length === 0 ? (
          <p className="vazio">Nenhum sinal ainda.</p>
        ) : (
          <ul className="lista-sinais">
            {sinais.map((s) => (
              <Sinal
                key={s.id}
                sinal={s}
                onRemover={onRemoverSinal}
                desabilitado={desabilitado}
              />
            ))}
          </ul>
        )}
      </section>

      {fechada ? (
        <Diagnostico hipotese={fechada} />
      ) : (
        <section>
          <h3>Hipóteses</h3>
          {hipoteses.length === 0 ? (
            <p className="vazio">Aguardando evidência.</p>
          ) : (
            <ul className="lista-hipoteses">
              {hipoteses.map((h, i) => (
                <Hipotese key={h.id} hipotese={h} destaque={i === 0} />
              ))}
            </ul>
          )}
        </section>
      )}
    </aside>
  );
}
