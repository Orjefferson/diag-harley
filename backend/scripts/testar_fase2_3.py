#!/usr/bin/env python3
"""Smoke test das fases 2 e 3 (MotorProlog + NLU)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.nlu.extrator import extrair
from app.prolog.motor import MotorProlog


CASOS = [
    (
        "A Harley não liga, faz um clique rápido e o farol está fraco.",
        "bateria_descarregada",
        "fechada",
        None,
    ),
    (
        "A moto não liga.",
        "solenoide_partida",
        "parcial",
        "clique_rapido",
    ),
    (
        "Acendeu a luz do óleo e o motor está batendo.",
        "oleo_baixo_pressao",
        "fechada",
        None,
    ),
    (
        "Não acendeu a luz do óleo. Só tem um tic-tic forte na marcha lenta.",
        "tensionador_comando",
        "fechada",
        None,
    ),
]


def main() -> int:
    motor = MotorProlog()
    assert motor.disponivel, f"Prolog indisponível: {motor.saude()}"
    falhas = 0
    for frase, esperado_id, esperado_sit, esperado_perg in CASOS:
        ext = extrair(frase)
        res = motor.diagnosticar(ext.presentes, ext.ausentes)
        top = res.hipoteses[0] if res.hipoteses else None
        ok = (
            top is not None
            and top.id == esperado_id
            and top.situacao == esperado_sit
            and res.proxima_pergunta == esperado_perg
        )
        status = "OK" if ok else "FALHA"
        print(f"[{status}] {frase}")
        print(
            f"       sinais={ext.presentes} aus={ext.ausentes} "
            f"top={None if not top else (top.id, top.situacao)} "
            f"perg={res.proxima_pergunta}"
        )
        if not ok:
            falhas += 1
            print(
                f"       esperado id={esperado_id} sit={esperado_sit} perg={esperado_perg}"
            )
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
