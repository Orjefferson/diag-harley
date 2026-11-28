import type { Hipotese } from "../tipos";

interface Props {
  hipotese: Hipotese;
}

export function Diagnostico({ hipotese }: Props) {
  return (
    <article className="diagnostico">
      <header>
        <p className="diagnostico-rotulo">Diagnóstico</p>
        <h2>{hipotese.nome}</h2>
        <p className="diagnostico-meta">
          Confiança {Math.round(hipotese.confianca * 100)}% · gravidade{" "}
          {hipotese.gravidade}
        </p>
      </header>

      {hipotese.gravidade === "alta" && (
        <p className="aviso-alta" role="alert">
          Pare a moto antes de seguir as verificações.
        </p>
      )}

      {hipotese.explicacao.length > 0 && (
        <section>
          <h3>Sinais que pesaram</h3>
          <ul>
            {hipotese.explicacao.map((s) => (
              <li key={s}>{s.replaceAll("_", " ")}</li>
            ))}
          </ul>
        </section>
      )}

      {hipotese.verificacoes.length > 0 && (
        <section>
          <h3>Verificações</h3>
          <ol>
            {hipotese.verificacoes.map((v, i) => (
              <li key={i}>{v}</li>
            ))}
          </ol>
        </section>
      )}
    </article>
  );
}
