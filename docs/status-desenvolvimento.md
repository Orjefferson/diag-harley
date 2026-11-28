# Status do desenvolvimento — DiagHarley

Atualizado em: **28/nov/2026**

| Fase | Status | Evidência |
| --- | --- | --- |
| 0 Domínio / spec | ✅ | `docs/especificacao.md`, plano liberado |
| 1 Base Prolog | ✅ | `harley.pl` — **30 defeitos** (10 originais + 20 nos 4 eixos) |
| 2 MotorProlog | ✅ | `backend/app/prolog/motor.py` (pyswip + fallback `swipl`) |
| 3 NLU | ✅ | Extrator com fillers + matching flexível; léxico ampliado (conjugações/gírias) |
| 4 API | ✅ | `backend/app/main.py` + `sessao.py` — FastAPI, CORS, log, `/saude` |
| 5 React | ✅ | `frontend/` — Vite + React + TypeScript |
| 6 Integração | ✅ | Casos 1–3 OK; léxico “não está ligando”; botão Nova sessão |
| 7 Docker | ✅ | `docker compose up --build` — UI :8080, API :8000 |
| 8 PDF / PPT / ZIP | ⏳ | Próximo (pasta `entrega/`) |

### Expansão Prolog (28/nov)

Eixos com ≥5 defeitos cada: freios/pneus/direção · transmissão/correia/eixo · elétrica · combustível fino.  
Smoke: `scripts/testar_fase2_3.py`, `scripts/testar_fase4.py`, `scripts/testar_expansao_prolog.py`.

### NLU reforçado (28/nov)

- Remoção de fillers na comparação (`está`, `bem`, `muito`, `parece`…).
- Expressão do léxico casa como subsequência (gaps curtos / “e” / “mas”).
- Mais conjugações e gírias no `lexico.py`.

## Validação Fases 1–4

```bash
cd backend && source .venv/bin/activate
PYTHONPATH=. python scripts/testar_fase2_3.py
PYTHONPATH=. python scripts/testar_fase4.py
```

| Caso | Via | Resultado |
| --- | --- | --- |
| 1 | frase HTTP | `diagnosticado` / bateria |
| 2 | frase + sinal HTTP | `perguntando` → bateria |
| 3a | frase HTTP | óleo, gravidade alta |
| 3b | frase HTTP | tensionador |

## Subir a API

```bash
cd backend && source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
# GET http://localhost:8000/saude
```

## Cliente React

```bash
cd frontend && npm install && npm run dev
# http://localhost:5173  (API em :8000)
```

## Integração

Roteiro: `docs/roteiro-integracao.md`.  
Ajustes feitos na Fase 6: sinônimos “não está ligando/pegando”; botão **Nova sessão** no React.

## Docker

```bash
docker compose up --build
# http://localhost:8080  ·  http://localhost:8000/saude
```

## Documentação de código

- Guia para colegas apresentarem: [`guia-apresentacao-equipe.md`](guia-apresentacao-equipe.md)
- Mapa completo dos módulos: [`documentacao-codigo.md`](documentacao-codigo.md)

## Próximo incremento

Fase 8: PDF, PPT, prints e ZIP da disciplina.
