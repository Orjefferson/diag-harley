# Backend

API FastAPI, extrator de linguagem natural e motor Prolog.

## Já existe

- `app/prolog/harley.pl` — base (Fase 1 ✅)
- `app/prolog/motor.py` — MotorProlog (Fase 2 ✅)
- `app/nlu/` — léxico e extrator (Fase 3 ✅)
- `app/main.py`, `sessao.py` — FastAPI (Fase 4 ✅)

## Em seguida

- Frontend React (Fase 5), fora deste diretório

## Subir a API

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Testes

```bash
PYTHONPATH=. python scripts/testar_fase2_3.py
PYTHONPATH=. python scripts/testar_fase4.py
```
