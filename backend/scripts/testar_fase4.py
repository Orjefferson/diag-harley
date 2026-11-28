#!/usr/bin/env python3
"""Smoke test da Fase 4 (API FastAPI) via TestClient."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from app.main import app


def main() -> int:
    client = TestClient(app)
    falhas = 0

    r = client.get("/saude")
    assert r.status_code == 200, r.text
    saude = r.json()
    print("saude", saude)
    if saude.get("prolog") != "ok":
        print("FALHA: Prolog indisponível")
        return 1

    # Caso 1 — conclusão direta
    sid = client.post("/sessoes").json()["id"]
    r = client.post(
        f"/sessoes/{sid}/mensagens",
        json={
            "texto": "A Harley não liga, faz um clique rápido e o farol está fraco."
        },
    )
    body = r.json()
    ok = (
        r.status_code == 200
        and body["estado"] == "diagnosticado"
        and body["hipoteses"]
        and body["hipoteses"][0]["id"] == "bateria_descarregada"
        and body["hipoteses"][0]["situacao"] == "fechada"
        and body["pergunta"] is None
    )
    print(("[OK]" if ok else "[FALHA]"), "caso1", body["estado"], body["hipoteses"][0]["id"] if body.get("hipoteses") else None)
    falhas += 0 if ok else 1

    # Caso 2 — pergunta + resposta
    sid = client.post("/sessoes").json()["id"]
    r = client.post(
        f"/sessoes/{sid}/mensagens",
        json={"texto": "A moto não liga."},
    )
    body = r.json()
    ok = (
        r.status_code == 200
        and body["estado"] == "perguntando"
        and body["pergunta"]
        and body["pergunta"]["id"] == "clique_rapido"
    )
    print(("[OK]" if ok else "[FALHA]"), "caso2a", body.get("estado"), body.get("pergunta"))
    falhas += 0 if ok else 1

    r = client.post(
        f"/sessoes/{sid}/mensagens",
        json={"sinal": "clique_rapido", "valor": "presente"},
    )
    body = r.json()
    # pode fechar com clique ou pedir farol — aceita diagnosticado bateria ou perguntando luzes
    ok = r.status_code == 200 and body["estado"] in {"diagnosticado", "perguntando", "coletando"}
    if body["estado"] == "diagnosticado":
        ok = ok and body["hipoteses"][0]["id"] == "bateria_descarregada"
    print(("[OK]" if ok else "[FALHA]"), "caso2b", body.get("estado"), body["hipoteses"][0]["id"] if body.get("hipoteses") else None)
    falhas += 0 if ok else 1

    if body["estado"] == "perguntando" and body.get("pergunta"):
        pid = body["pergunta"]["id"]
        r = client.post(
            f"/sessoes/{sid}/mensagens",
            json={"sinal": pid, "valor": "presente"},
        )
        body = r.json()
        ok = (
            body["estado"] == "diagnosticado"
            and body["hipoteses"][0]["id"] == "bateria_descarregada"
        )
        print(("[OK]" if ok else "[FALHA]"), "caso2c", body.get("estado"))
        falhas += 0 if ok else 1

    # Caso 3a — óleo
    sid = client.post("/sessoes").json()["id"]
    r = client.post(
        f"/sessoes/{sid}/mensagens",
        json={"texto": "Acendeu a luz do óleo e o motor está batendo."},
    )
    body = r.json()
    ok = (
        body["estado"] == "diagnosticado"
        and body["hipoteses"][0]["id"] == "oleo_baixo_pressao"
        and body["hipoteses"][0]["gravidade"] == "alta"
    )
    print(("[OK]" if ok else "[FALHA]"), "caso3a", body.get("estado"), body["hipoteses"][0] if body.get("hipoteses") else None)
    falhas += 0 if ok else 1

    # Caso 3b — tensionador
    sid = client.post("/sessoes").json()["id"]
    r = client.post(
        f"/sessoes/{sid}/mensagens",
        json={
            "texto": "Não acendeu a luz do óleo. Só tem um tic-tic forte na marcha lenta."
        },
    )
    body = r.json()
    ok = (
        body["estado"] == "diagnosticado"
        and body["hipoteses"][0]["id"] == "tensionador_comando"
    )
    print(("[OK]" if ok else "[FALHA]"), "caso3b", body.get("estado"), body["hipoteses"][0]["id"] if body.get("hipoteses") else None)
    falhas += 0 if ok else 1

    # 404
    r = client.get("/sessoes/inexistente")
    ok = r.status_code == 404
    print(("[OK]" if ok else "[FALHA]"), "404 sessao")
    falhas += 0 if ok else 1

    # 422
    sid = client.post("/sessoes").json()["id"]
    r = client.post(f"/sessoes/{sid}/mensagens", json={})
    ok = r.status_code == 422
    print(("[OK]" if ok else "[FALHA]"), "422 corpo vazio", r.status_code)
    falhas += 0 if ok else 1

    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
