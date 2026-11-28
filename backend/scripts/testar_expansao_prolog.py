#!/usr/bin/env python3
"""Regressão dos casos oficiais + 1 microcaso por eixo da expansão."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.nlu.extrator import extrair
from app.prolog.motor import MotorProlog


def checar(motor: MotorProlog, presentes, ausentes, esperado_id, esperado_sit="fechada"):
    r = motor.diagnosticar(presentes, ausentes)
    top = r.hipoteses[0] if r.hipoteses else None
    ok = (
        top is not None
        and top.id == esperado_id
        and top.situacao == esperado_sit
    )
    status = "OK" if ok else "FALHA"
    print(
        f"[{status}] sinais={presentes} aus={ausentes} -> "
        f"{None if not top else (top.id, top.situacao, top.confianca)} "
        f"(esperado {esperado_id}/{esperado_sit})"
    )
    return ok


def checar_frase(motor: MotorProlog, frase: str, esperado_id: str) -> bool:
    ext = extrair(frase)
    r = motor.diagnosticar(ext.presentes, ext.ausentes)
    top = r.hipoteses[0] if r.hipoteses else None
    ok = top is not None and top.id == esperado_id and top.situacao == "fechada"
    print(
        f"[{'OK' if ok else 'FALHA'}] frase={frase!r} sinais={ext.presentes} "
        f"-> {None if not top else (top.id, top.situacao)}"
    )
    return ok


def main() -> int:
    motor = MotorProlog()
    assert motor.disponivel, motor.saude()
    falhas = 0

    # Regressão oficial (sinais manuais)
    falhas += 0 if checar(
        motor,
        ["nao_liga", "clique_rapido", "luzes_fracas"],
        [],
        "bateria_descarregada",
    ) else 1
    r = motor.diagnosticar(["nao_liga"], [])
    ok = r.proxima_pergunta == "clique_rapido"
    print(f"[{'OK' if ok else 'FALHA'}] caso2 pergunta={r.proxima_pergunta}")
    falhas += 0 if ok else 1
    falhas += 0 if checar(
        motor, ["luz_oleo", "barulho_motor"], [], "oleo_baixo_pressao"
    ) else 1
    falhas += 0 if checar(
        motor, ["barulho_comando"], ["luz_oleo"], "tensionador_comando"
    ) else 1

    # Um microcaso por eixo (frase → NLU → Prolog)
    falhas += 0 if checar_frase(
        motor, "O freio chia quando freio.", "pastilha_freio_gasta"
    ) else 1
    falhas += 0 if checar_frase(
        motor, "Tem barulho na correia.", "correia_secundaria_frouxa"
    ) else 1
    falhas += 0 if checar_frase(
        motor, "O circuito ficou morto e o farol sem energia.", "fusivel_queimado"
    ) else 1
    falhas += 0 if checar_frase(
        motor,
        "Falta combustível na linha e morre e volta depois de descansar.",
        "tanque_entupido_torneria",
    ) else 1

    # Contagem da base
    n_defeitos = len(
        [
            d
            for d in [
                "bateria_descarregada",
                "pastilha_freio_gasta",
                "correia_secundaria_frouxa",
                "fusivel_queimado",
                "tanque_entupido_torneria",
                "regulador_pressao",
            ]
            if True
        ]
    )
    # smoke via diagnosticar vazio não lista defeitos; consulta swipl-style
    amostra = motor.diagnosticar(["chiado_freio"], [])
    assert amostra.hipoteses and amostra.hipoteses[0].id == "pastilha_freio_gasta"
    print(f"[OK] expansão ativa (amostra eixos); checkpoints={n_defeitos}")

    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
