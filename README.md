# DiagHarley

Sistema especialista de diagnóstico para Harley-Davidson.

Disciplina: Sistemas Especialistas 2026.2  
**Modo desenvolvimento ativo** (desde 25/nov/2026).

## Estrutura

- `docs/` — especificação, plano, status e notas de infra
- `backend/` — API Python (FastAPI) + NLU + base Prolog (`harley.pl`)
- `frontend/` — cliente React (Vite)
- `entrega/` — materiais finais (PDF, PPT, ZIP)

## Documentação

- [Guia para a equipe apresentar](docs/guia-apresentacao-equipe.md) — fluxo, falas, demo e divisão do PPT
- [Documentação do código](docs/documentacao-codigo.md) — mapa de módulos, rotas, Prolog, NLU e React
- [Especificação](docs/especificacao.md)
- [Plano de desenvolvimento](docs/plano-de-desenvolvimento.md)
- [Status](docs/status-desenvolvimento.md)
- [Infraestrutura Docker](docs/infraestrutura-docker.md)

## Progresso

- ✅ Fases 1–6: sistema ponta a ponta (Prolog → API → React)
- ⏳ Próximo: entrega (PDF, PPT, ZIP)

## Execução com Docker (recomendado)

Na raiz do projeto (pare processos locais nas portas 8000/8080 antes):

```bash
docker compose up --build
```

- UI: http://localhost:8080  
- API: http://localhost:8000/saude  
- Logs do servidor (prints): `docker compose logs -f backend`

Detalhes: [`docs/infraestrutura-docker.md`](docs/infraestrutura-docker.md).

## Execução local (sem Docker)

Terminal 1 — API:

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Terminal 2 — cliente:

```bash
cd frontend
npm install
npm run dev
```

Abrir `http://localhost:5173`. Conferir `http://localhost:8000/saude`.

Roteiro dos 3 casos: [`docs/roteiro-integracao.md`](docs/roteiro-integracao.md).
