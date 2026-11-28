export type EstadoSessao =
  | "coletando"
  | "perguntando"
  | "diagnosticado"
  | "inconclusivo";

export type ValorSinal = "presente" | "ausente";

export interface Reconhecido {
  id: string;
  valor: ValorSinal;
  trecho: string;
}

export interface Sinal {
  id: string;
  valor: ValorSinal;
  rotulo: string;
}

export interface Hipotese {
  id: string;
  nome: string;
  gravidade: "baixa" | "media" | "alta" | string;
  confianca: number;
  situacao: "fechada" | "parcial" | string;
  explicacao: string[];
  verificacoes: string[];
}

export interface Pergunta {
  id: string;
  texto: string;
}

export interface RespostaSessao {
  estado: EstadoSessao | string;
  reconhecidos: Reconhecido[];
  nao_reconhecido: string[];
  sinais: Sinal[];
  hipoteses: Hipotese[];
  pergunta: Pergunta | null;
  mensagem: string;
}

export interface Saude {
  api: string;
  prolog: string;
  base: string;
}

export interface MensagemChat {
  id: string;
  autor: "usuario" | "sistema";
  texto: string;
}
