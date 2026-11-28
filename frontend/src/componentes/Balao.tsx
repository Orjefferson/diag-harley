interface Props {
  autor: "usuario" | "sistema";
  texto: string;
}

export function Balao({ autor, texto }: Props) {
  return (
    <div className={`balao balao-${autor}`}>
      <span className="balao-autor">
        {autor === "usuario" ? "Você" : "DiagHarley"}
      </span>
      <p>{texto}</p>
    </div>
  );
}
