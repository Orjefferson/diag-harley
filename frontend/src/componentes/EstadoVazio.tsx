import { useState } from "react";

export interface Eixo {
  id: string;
  titulo: string;
  descricao: string;
  sugestoes: string[];
}

export const EIXOS: Eixo[] = [
  {
    id: "partida",
    titulo: "Partida e carga",
    descricao: "Não liga, cliques, farol fraco, luz da bateria",
    sugestoes: [
      "A Harley não liga, faz um clique rápido e o farol está fraco.",
      "A moto não liga.",
      "A luz da bateria acendeu e a moto morre andando.",
    ],
  },
  {
    id: "freios",
    titulo: "Freios, pneus e direção",
    descricao: "Chiado, vibração, freio mole, puxa para o lado",
    sugestoes: [
      "O freio chia quando freio.",
      "O guidão vibra na frenagem.",
      "A moto puxa para o lado e vibra em alta.",
      "O freio está mole e com curso longo.",
      "Tem folga no guidão e trepida na curva.",
    ],
  },
  {
    id: "transmissao",
    titulo: "Transmissão e eixo",
    descricao: "Correia, tranco, cardã, marcha, vazamento",
    sugestoes: [
      "Tem barulho na correia.",
      "Dá tranco ao acelerar e bate ao engatar.",
      "Vibração do cardã sob carga.",
      "A marcha não entra.",
      "Está vazando óleo na correia / primário.",
    ],
  },
  {
    id: "eletrica",
    titulo: "Elétrica",
    descricao: "Fusível, kill switch, faísca, relé, massa",
    sugestoes: [
      "O circuito ficou morto e o farol sem energia.",
      "Corta ao mexer no guidão.",
      "O motor gira e não pega e não tem faísca.",
      "Nada acontece na partida — silêncio total.",
      "Falha elétrica intermitente e luzes piscando.",
    ],
  },
  {
    id: "combustivel",
    titulo: "Combustível",
    descricao: "Filtro, injetor, tanque, pressão, gasolina ruim",
    sugestoes: [
      "Falta combustível na linha e morre e volta depois de descansar.",
      "Falha ao acelerar, perdeu força e morre em marcha.",
      "Motor falhando parado e consumo alto.",
      "Cheiro de gasolina estragada e falha na aceleração.",
      "Pressão de combustível baixa e o motor gira e não pega.",
    ],
  },
  {
    id: "oleo_motor",
    titulo: "Óleo e motor",
    descricao: "Luz do óleo, temperatura, tic-tic do comando",
    sugestoes: [
      "Acendeu a luz do óleo e o motor está batendo.",
      "Não acendeu a luz do óleo. Só tem um tic-tic forte na marcha lenta.",
      "Óleo quente, luz de temperatura e vapor no motor.",
    ],
  },
];

interface Props {
  onEscolherSugestao: (texto: string) => void;
  desabilitado: boolean;
}

export function EstadoVazio({ onEscolherSugestao, desabilitado }: Props) {
  const [eixoId, setEixoId] = useState<string | null>(null);
  const eixo = EIXOS.find((e) => e.id === eixoId) ?? null;

  return (
    <div className="estado-vazio">
      <div className="eixos" role="list">
        {EIXOS.map((e) => (
          <button
            key={e.id}
            type="button"
            role="listitem"
            className={`eixo-botao ${eixoId === e.id ? "ativo" : ""}`}
            onClick={() => setEixoId(eixoId === e.id ? null : e.id)}
            disabled={desabilitado}
          >
            <strong>{e.titulo}</strong>
            <span>{e.descricao}</span>
          </button>
        ))}
      </div>

      {eixo && (
        <div className="eixo-sugestoes">
          <p>
            Sugestões — <strong>{eixo.titulo}</strong> (preenchem o campo):
          </p>
          <ul>
            {eixo.sugestoes.map((s) => (
              <li key={s}>
                <button
                  type="button"
                  onClick={() => onEscolherSugestao(s)}
                  disabled={desabilitado}
                >
                  {s}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
