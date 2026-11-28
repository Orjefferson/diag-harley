import type { RespostaSessao, Saude, ValorSinal } from "./tipos";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function pedir<T>(caminho: string, init?: RequestInit): Promise<T> {
  const resposta = await fetch(`${API_URL}${caminho}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!resposta.ok) {
    let detalhe = `Erro HTTP ${resposta.status}`;
    try {
      const corpo = await resposta.json();
      detalhe = corpo.detalhe ?? corpo.detail ?? detalhe;
      if (typeof detalhe !== "string") {
        detalhe = JSON.stringify(detalhe);
      }
    } catch {
      /* ignore */
    }
    throw new Error(detalhe);
  }

  if (resposta.status === 204) {
    return undefined as T;
  }
  return (await resposta.json()) as T;
}

export async function verificarSaude(): Promise<Saude> {
  return pedir<Saude>("/saude");
}

export async function criarSessao(): Promise<{ id: string; estado: string }> {
  return pedir("/sessoes", { method: "POST" });
}

export async function obterSessao(id: string): Promise<RespostaSessao> {
  return pedir<RespostaSessao>(`/sessoes/${id}`);
}

export async function enviarTexto(
  sessaoId: string,
  texto: string,
): Promise<RespostaSessao> {
  return pedir<RespostaSessao>(`/sessoes/${sessaoId}/mensagens`, {
    method: "POST",
    body: JSON.stringify({ texto }),
  });
}

export async function enviarSinal(
  sessaoId: string,
  sinal: string,
  valor: ValorSinal,
): Promise<RespostaSessao> {
  return pedir<RespostaSessao>(`/sessoes/${sessaoId}/mensagens`, {
    method: "POST",
    body: JSON.stringify({ sinal, valor }),
  });
}

export async function removerSinal(
  sessaoId: string,
  sinalId: string,
): Promise<RespostaSessao> {
  return pedir<RespostaSessao>(`/sessoes/${sessaoId}/sinais/${sinalId}`, {
    method: "DELETE",
  });
}

export { API_URL };
