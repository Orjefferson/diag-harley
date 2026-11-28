# Documentação do código — DiagHarley

Referência de **todo o código de aplicação** do repositório (sem `node_modules`, `.venv` nem artefatos de build). Complementa a [especificação](especificacao.md) (comportamento) e a [infra Docker](infraestrutura-docker.md) (execução).

---

## 1. Mapa do repositório

```
sistemas-especialistas/
├── docker-compose.yml          # sobe backend + frontend
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py             # FastAPI: rotas, estado, mensagens
│   │   ├── sessao.py           # sessões em memória
│   │   ├── nlu/
│   │   │   ├── lexico.py       # português → id de sinal
│   │   │   └── extrator.py     # matching flexível + negação
│   │   └── prolog/
│   │       ├── harley.pl       # cérebro (regras + diagnosticar/4)
│   │       └── motor.py        # ponte Python ↔ SWI-Prolog
│   └── scripts/                # testes manuais de fase
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    └── src/
        ├── main.tsx            # bootstrap React
        ├── App.tsx             # orquestra sessão e chat
        ├── api.ts              # cliente HTTP
        ├── tipos.ts            # contratos TypeScript
        ├── estilos.css
        └── componentes/        # UI
```

Fluxo ponta a ponta:

```mermaid
sequenceDiagram
  participant UI as React
  participant API as FastAPI
  participant NLU as extrator+lexico
  participant Sess as sessao
  participant Motor as MotorProlog
  participant PL as harley.pl

  UI->>API: POST /sessoes/{id}/mensagens {texto}
  API->>NLU: extrair(frase)
  NLU-->>API: presentes / ausentes
  API->>Sess: fundir sinais
  API->>Motor: diagnosticar(presentes, ausentes)
  Motor->>PL: diagnosticar/4
  PL-->>Motor: hipóteses + pergunta
  Motor-->>API: ResultadoProlog
  API-->>UI: RespostaSessao (estado, mensagem, painel)
```

---

## 2. Backend Python

### 2.1 `app/main.py` — interface do especialista

Responsável por: CORS, modelos Pydantic, rotas HTTP, decisão de **estado da sessão** e textos falados ao piloto. **Não** calcula confiança: só chama o Prolog e aplica as regras da especificação (§8).

| Símbolo | Papel |
| --- | --- |
| `motor` | Instância global de `MotorProlog` |
| `sessoes` | `RepositorioSessoes` em memória |
| `_ROTULOS` | Mapa sinal → texto curto derivado de `sinal/2` do Prolog |
| `_decidir_estado` | `diagnosticado` / `perguntando` / `inconclusivo` / `coletando` |
| `_avaliar` | Lista sinais → Prolog → monta `RespostaSessao` + logs |
| `_mensagem` | Frase natural de confirmação / diagnóstico / pedido de mais sinais |

**Estados**

| Estado | Quando |
| --- | --- |
| `coletando` | Há hipóteses parciais ou ainda falta evidência; sem pergunta agora |
| `perguntando` | Prolog sugeriu sinal e a sessão ainda pode perguntar (máx. 3) |
| `diagnosticado` | Existe hipótese com `situacao == fechada` |
| `inconclusivo` | Melhor confiança &lt; 0,35 e não há mais pergunta útil |

**Rotas**

| Método | Caminho | Função |
| --- | --- | --- |
| `GET` | `/saude` | `{ api, prolog, base }` |
| `POST` | `/sessoes` | Cria sessão → `{ id, estado }` (201) |
| `GET` | `/sessoes/{id}` | Última `RespostaSessao` (ou boas-vindas) |
| `POST` | `/sessoes/{id}/mensagens` | Corpo: `{ texto }` **ou** `{ sinal, valor }` |
| `DELETE` | `/sessoes/{id}/sinais/{sinal_id}` | Remove sinal e reavalia |

**Corpo de mensagem (`MensagemIn`)**

- Exatamente um modo: texto livre **ou** resposta Sim/Não (`sinal` + `valor` ∈ `presente`|`ausente`).
- Texto sem sinal reconhecido: **não** consulta Prolog; mantém estado; devolve exemplos.

**Logs** (prints da disciplina): `frase`, `sinais`, query `diagnosticar(...)`, `resposta = estado:...`.

---

### 2.2 `app/sessao.py` — memória de conversa

| Tipo | Campos / métodos |
| --- | --- |
| `Sessao` | `id`, `sinais` (id → presente/ausente), `perguntas_feitas`, `estado`, `ultimo` |
| | `fundir`, `definir_sinal`, `remover_sinal`, `listas()`, `pode_perguntar()`, `registrar_pergunta()` |
| `RepositorioSessoes` | `criar()`, `obter()` — dicionário em processo |

`MAX_PERGUNTAS = 3`. Reiniciar o processo (ou o container) apaga tudo.

---

### 2.3 `app/nlu/lexico.py` — vocabulário

| Constante / função | Conteúdo |
| --- | --- |
| `LEXICO` | Lista `(expressão_pt, id_sinal)` — formas com/sem acento e variantes |
| `SUJEITOS_IGNORADOS` | “a harley”, “a moto”, modelos… removidos antes do match |
| `NEGACOES` | `nao`, `não`, `sem`, `nenhum`, `nunca` |
| `EXEMPLOS_FRASE` | Frases sugeridas quando o NLU falha |
| `ROTULOS_CURTOS` | Id técnico → rótulo humano (UI/API) |
| `pares_lexico()` | Cópia do léxico para o extrator |
| `rotulo_curto(id)` | Lookup com fallback `id` com `_` → espaço |

Os **ids** batem com `sinal/2` em `harley.pl`. Ampliar domínio = novo `sinal` + `indica` no Prolog **e** entradas no léxico.

---

### 2.4 `app/nlu/extrator.py` — linguagem natural

Pipeline de `extrair(texto) → Extracao`:

1. `_normalizar` — minúsculas, sem acento, pontuação → vírgula, gírias (`pq`, `tc`…).
2. `_remover_sujeitos` — tira sujeitos do léxico.
3. Tokeniza; marca tokens **ocupados** a cada match.
4. Percorre o léxico do **mais longo** para o mais curto.
5. `_encontrar_sequencia` — subsequência ordenada com gaps (fillers, conjunções, ruído curto ≤ 3).
6. `_negado_antes` — se há negação no trecho (entre vírgulas/`e`/`mas`), marca `ausente`.
7. Restos não ocupados → `nao_reconhecido` (filtrando ruído).

Tipos:

- `SinalReconhecido(id, valor, trecho)`
- `Extracao` com propriedades `presentes` / `ausentes`

`exemplos()` devolve `EXEMPLOS_FRASE` para a mensagem de falha do NLU.

---

### 2.5 `app/prolog/motor.py` — ponte Prolog

| Peça | Papel |
| --- | --- |
| `Hipotese` / `ResultadoProlog` | Dataclasses espelhando o contrato do `diagnosticar/4` |
| `MotorProlog` | Consulta `harley.pl` |
| Modo `pyswip` | Preferido: `Prolog().consult` + query |
| Modo `swipl` | Fallback: subprocess `swipl -s harley.pl -g ...` e parse de linhas |
| `diagnosticar(presentes, ausentes)` | Valida átomos `[a-z][a-z0-9_]*` e devolve top hipóteses + pergunta |
| `perguntas` / `pergunta_de` | Mapa id → texto de `sinal/2` |
| `saude()` | `{ prolog, base, modo }` |

A **conclusão** (confiança, fechamento, pergunta) **só** sai do Prolog; o motor só serializa.

---

### 2.6 `app/prolog/harley.pl` — cérebro

Contrato:

```prolog
diagnosticar(+Presentes, +Ausentes, -Hipoteses, -ProximaPergunta).
% Hipótese = [Id, Nome, Gravidade, Confianca, Situacao, Explicacao, Verificacoes]
% ProximaPergunta = IdDoSinal | []
```

**Fatos**

| Predicado | Significado |
| --- | --- |
| `sinal(Id, Pergunta)` | Evidência observável + texto Sim/Não |
| `defeito(Id, Nome, Gravidade)` | Hipótese (`baixa` \| `media` \| `alta`) |
| `obrigatorio(Defeito, Sinal)` | Precisa estar presente para fechar |
| `exclui(Defeito, Sinal)` | Se presente, descarta o defeito |
| `indica(Defeito, Sinal, Peso)` | Peso do indício (1–3) |
| `verificacao(Defeito, Ordem, Texto)` | Passos sugeridos ao piloto |

**Inferência (`diagnosticar/4`)**

1. Para cada `defeito` não excluído: `confianca = soma(pesos presentes) / soma(todos os pesos)`.
2. Mantém só `C > 0`; ordena; **top 3**.
3. `situacao = fechada` se obrigatórios ok **e** `C >= 0.60`; senão `parcial`.
4. `escolher_pergunta`: se líder fechada → `[]`; senão obrigatório desconhecido; senão melhor desempate entre 1ª e 2ª; senão maior indício faltante da líder.

Escopo atual: **~49 sinais**, **30 defeitos**, eixos partida/carga, freios/pneus, transmissão, elétrica, combustível, óleo/motor.

---

### 2.7 Scripts de teste (`backend/scripts/`)

| Script | O que valida |
| --- | --- |
| `testar_fase2_3.py` | Motor + NLU + casos básicos do Prolog |
| `testar_fase4.py` | API (`TestClient`) `/saude` e fluxo de sessão |
| `testar_expansao_prolog.py` | Cobertura dos 30 defeitos / eixos |

Rodar com o venv ativo e SWI-Prolog instalado, a partir de `backend/`.

### 2.8 Dependências (`requirements.txt`)

`fastapi`, `uvicorn`, `pydantic`, `pyswip`, `httpx` (testes). Imagem Docker instala também `swi-prolog`.

---

## 3. Frontend React (Vite + TypeScript)

### 3.1 Entrada

| Arquivo | Papel |
| --- | --- |
| `main.tsx` | `createRoot` + `StrictMode` + `estilos.css` |
| `vite-env.d.ts` | Tipagem de `import.meta.env` |
| `estilos.css` | Layout conversa + painel, eixos, hipóteses, diagnóstico |

### 3.2 `tipos.ts` — contrato com a API

Espelha `RespostaSessao` do backend: `estado`, `reconhecidos`, `nao_reconhecido`, `sinais`, `hipoteses`, `pergunta`, `mensagem`. Também `Saude`, `MensagemChat`, `ValorSinal`.

### 3.3 `api.ts` — HTTP

`API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000"`.

- Dev local: aponta para `:8000`.
- Docker: `VITE_API_URL=""` no build → URLs relativas; nginx faz proxy de `/saude` e `/sessoes`.

Funções: `verificarSaude`, `criarSessao`, `obterSessao`, `enviarTexto`, `enviarSinal`, `removerSinal`. Erros HTTP viram `Error` com `detalhe`/`detail`.

### 3.4 `App.tsx` — orquestração

Estado React: `sessaoId`, `resposta`, `mensagens`, rascunho, flags de servidor/envio/erro.

- `geracaoRef` + `sessaoIdRef`: evita race ao clicar **Nova sessão** (respostas antigas são descartadas).
- Ao montar: `iniciarSessao()` → `/saude` → `POST /sessoes`.
- `onEnviarTexto` / `onResponder` / `onRemoverSinal` atualizam chat + painel via `aplicarResposta`.
- Layout: `Conversa` (esquerda) + `Painel` (direita).

### 3.5 Componentes

| Arquivo | Responsabilidade |
| --- | --- |
| `Conversa.tsx` | Lista de balões, estado vazio, aviso de trecho não usado, Sim/Não, campo |
| `EstadoVazio.tsx` | Seis **eixos** com sugestões que preenchem o input (não enviam sozinhas) |
| `Campo.tsx` | Form: input + Enviar |
| `Balao.tsx` | Mensagem usuário / sistema |
| `Painel.tsx` | Estado, chips de sinais, hipóteses **ou** diagnóstico fechado |
| `Sinal.tsx` | Rótulo + presente/ausente + remover |
| `Hipotese.tsx` | Nome, %, barra; destaque na 1ª |
| `Diagnostico.tsx` | Hipótese fechada: confiança, gravidade, explicação, verificações; alerta se gravidade alta |

---

## 4. Docker e proxy

| Arquivo | Conteúdo |
| --- | --- |
| `docker-compose.yml` | Serviço `backend` (:8000) e `frontend` (:8080→80); frontend espera health do backend |
| `backend/Dockerfile` | `python:3.11-slim` + SWI-Prolog + `uvicorn` + `HEALTHCHECK /saude` |
| `frontend/Dockerfile` | Multi-stage: `npm ci` + build Vite → `nginx:1.27` |
| `frontend/nginx.conf` | `proxy_pass` de `/saude` e `/sessoes` → `http://backend:8000`; SPA `try_files` |

CORS no backend inclui `:5173` (Vite) e `:8080` (Docker).

---

## 5. Como ler o código na ordem da disciplina

1. **`harley.pl`** — onde mora o raciocínio (`indica`, `confianca`, `diagnosticar`).
2. **`motor.py`** — como o Python chama esse predicado.
3. **`lexico.py` + `extrator.py`** — como a frase vira listas de sinais.
4. **`sessao.py` + `main.py`** — como a conversa acumula evidência e escolhe o estado.
5. **`api.ts` + `App.tsx` + componentes** — como o piloto vê e responde.

Para comportamento esperado (casos, JSON, prints), use a [especificação](especificacao.md) e o [roteiro de integração](roteiro-integracao.md).
