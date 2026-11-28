# Roteiro de integração — Fase 6

Pré-requisito: API em `:8000` e React em `:5173`.

```bash
# terminal 1
cd backend && source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# terminal 2
cd frontend && npm run dev
```

Abrir `http://localhost:5173`. Usar **Nova sessão** entre os casos.

Empty state: descrever o problema **ou** escolher um eixo (sugestões preenchem o campo).

| Caso | Ação na UI | Esperado |
| --- | --- | --- |
| 1 | Eixo **Partida e carga** → 1ª sugestão + Enviar | Estado `diagnosticado`, **Bateria descarregada**, verificações de tensão |
| 2 | Nova sessão → “A moto não liga.” → **Sim** na pergunta do clique rápido | Pergunta aparece; depois bateria fecha (ou pede farol e fecha) |
| 3a | Nova sessão → eixo **Óleo e motor** → luz do óleo + batida | Óleo, gravidade alta, aviso para parar a moto |
| 3b | Nova sessão → sugestão do tic-tic sem luz do óleo | **Tensionador de corrente do comando** |

No terminal da API, cada mensagem deve gerar 4 linhas: `frase`, `sinais`, `prolog`, `resposta`.

Com Docker (UI em `:8080`): `docker compose logs -f backend` — ver [`infraestrutura-docker.md`](infraestrutura-docker.md).

Smoke automatizado (sem UI):

```bash
cd backend && source .venv/bin/activate
PYTHONPATH=. python scripts/testar_fase4.py
```

Validado em 28/nov/2026: casos 1, 2, 3a e 3b OK via HTTP; léxico aceita também “não está ligando”.
