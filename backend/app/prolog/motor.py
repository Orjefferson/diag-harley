"""Ponte Python ↔ Prolog. A conclusão permanece em harley.pl."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, Optional

BASE_DIR = Path(__file__).resolve().parent
HARLEY_PL = BASE_DIR / "harley.pl"


@dataclass
class Hipotese:
    id: str
    nome: str
    gravidade: str
    confianca: float
    situacao: str
    explicacao: List[str]
    verificacoes: List[str]


@dataclass
class ResultadoProlog:
    hipoteses: List[Hipotese]
    proxima_pergunta: Optional[str]


class MotorProlog:
    """Carrega harley.pl e expõe diagnosticar/saude/pergunta."""

    def __init__(self, caminho_base: Optional[Path] = None) -> None:
        self.caminho_base = Path(caminho_base) if caminho_base else HARLEY_PL
        self._prolog = None
        self._modo = "indisponivel"
        self._perguntas: dict[str, str] = {}
        self._carregar()

    def _carregar(self) -> None:
        if not self.caminho_base.is_file():
            self._modo = "indisponivel"
            return
        try:
            from pyswip import Prolog

            prolog = Prolog()
            prolog.consult(str(self.caminho_base.resolve()))
            self._prolog = prolog
            self._modo = "pyswip"
            self._perguntas = self._carregar_perguntas_pyswip()
            # smoke test
            self.diagnosticar([], [])
        except Exception:
            self._prolog = None
            if self._swipl_disponivel():
                self._modo = "swipl"
                self._perguntas = self._carregar_perguntas_swipl()
            else:
                self._modo = "indisponivel"

    def _swipl_disponivel(self) -> bool:
        try:
            r = subprocess.run(
                ["swipl", "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            return r.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False

    @property
    def disponivel(self) -> bool:
        return self._modo in {"pyswip", "swipl"}

    @property
    def modo(self) -> str:
        return self._modo

    @property
    def perguntas(self) -> dict[str, str]:
        """Mapa id do sinal → texto da pergunta."""
        return dict(self._perguntas)

    def saude(self) -> dict:
        return {
            "prolog": "ok" if self.disponivel else "erro",
            "base": self.caminho_base.name,
            "modo": self._modo,
        }

    def pergunta_de(self, sinal_id: str) -> Optional[str]:
        return self._perguntas.get(sinal_id)

    def diagnosticar(
        self, presentes: List[str], ausentes: List[str]
    ) -> ResultadoProlog:
        if not self.disponivel:
            raise RuntimeError("Base de conhecimento indisponível.")
        if self._modo == "pyswip":
            return self._diagnosticar_pyswip(presentes, ausentes)
        return self._diagnosticar_swipl(presentes, ausentes)

    # --- pyswip -------------------------------------------------------------

    def _carregar_perguntas_pyswip(self) -> dict[str, str]:
        assert self._prolog is not None
        out: dict[str, str] = {}
        for row in self._prolog.query("sinal(Id, Texto)"):
            out[self._atom(row["Id"])] = self._atom(row["Texto"])
        return out

    def _diagnosticar_pyswip(
        self, presentes: List[str], ausentes: List[str]
    ) -> ResultadoProlog:
        assert self._prolog is not None
        query = (
            f"diagnosticar({self._lista_prolog(presentes)}, "
            f"{self._lista_prolog(ausentes)}, H, P)"
        )
        rows = list(self._prolog.query(query))
        if not rows:
            return ResultadoProlog(hipoteses=[], proxima_pergunta=None)
        row = rows[0]
        hipoteses = [self._parse_hipotese(h) for h in row["H"]]
        return ResultadoProlog(
            hipoteses=hipoteses,
            proxima_pergunta=self._parse_pergunta(row["P"]),
        )

    # --- swipl subprocess ---------------------------------------------------

    def _carregar_perguntas_swipl(self) -> dict[str, str]:
        script = (
            "forall(sinal(Id, Texto), "
            "(write(Id), write('|'), write(Texto), nl)), halt."
        )
        out = self._rodar_swipl(script)
        perguntas: dict[str, str] = {}
        for line in out.splitlines():
            if "|" not in line:
                continue
            sid, texto = line.split("|", 1)
            perguntas[sid.strip()] = texto.strip()
        return perguntas

    def _diagnosticar_swipl(
        self, presentes: List[str], ausentes: List[str]
    ) -> ResultadoProlog:
        # Imprime uma hipótese por linha: id|nome|grav|conf|sit|exp;sep|ver;sep
        # e a pergunta na última linha: PERGUNTA|<id ou VAZIO>
        script = (
            f"diagnosticar({self._lista_prolog(presentes)}, "
            f"{self._lista_prolog(ausentes)}, H, P), "
            "forall(member([Id,Nome,Grav,Conf,Sit,Exp,Vers], H), ("
            "  write(Id), write('|'), write(Nome), write('|'), write(Grav), write('|'), "
            "  write(Conf), write('|'), write(Sit), write('|'), "
            "  atomic_list_concat(Exp, ';', ExpS), write(ExpS), write('|'), "
            "  atomic_list_concat(Vers, ';', VerS), write(VerS), nl"
            ")), "
            "(P == [] -> writeln('PERGUNTA|VAZIO') ; "
            " (write('PERGUNTA|'), writeln(P))), halt."
        )
        out = self._rodar_swipl(script)
        hipoteses: List[Hipotese] = []
        pergunta: Optional[str] = None
        for line in out.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith("PERGUNTA|"):
                valor = line.split("|", 1)[1].strip()
                pergunta = None if valor in {"VAZIO", "[]", ""} else valor
                continue
            partes = line.split("|")
            if len(partes) < 7:
                continue
            sid, nome, grav, conf, sit, exp_s, ver_s = partes[:7]
            hipoteses.append(
                Hipotese(
                    id=sid,
                    nome=nome,
                    gravidade=grav,
                    confianca=float(conf),
                    situacao=sit,
                    explicacao=[x for x in exp_s.split(";") if x],
                    verificacoes=[x for x in ver_s.split(";") if x],
                )
            )
        return ResultadoProlog(hipoteses=hipoteses, proxima_pergunta=pergunta)

    def _rodar_swipl(self, goal: str) -> str:
        r = subprocess.run(
            [
                "swipl",
                "-q",
                "-s",
                str(self.caminho_base.resolve()),
                "-g",
                goal,
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if r.returncode != 0:
            raise RuntimeError(r.stderr.strip() or "Falha ao consultar swipl.")
        return r.stdout

    # --- helpers ------------------------------------------------------------

    @staticmethod
    def _lista_prolog(itens: List[str]) -> str:
        limpos = []
        for item in itens:
            if not re.fullmatch(r"[a-z][a-z0-9_]*", item):
                raise ValueError(f"Sinal inválido para Prolog: {item!r}")
            limpos.append(item)
        return "[" + ", ".join(limpos) + "]"

    @staticmethod
    def _atom(valor: Any) -> str:
        if isinstance(valor, bytes):
            return valor.decode("utf-8")
        return str(valor)

    def _parse_pergunta(self, valor: Any) -> Optional[str]:
        if valor in (None, [], "[]"):
            return None
        if isinstance(valor, list) and not valor:
            return None
        texto = self._atom(valor)
        if texto in {"[]", ""}:
            return None
        return texto

    def _parse_hipotese(self, bruto: Any) -> Hipotese:
        # pyswip pode devolver lista Python ou string "hipotese(...)" / "[...]"
        if isinstance(bruto, (list, tuple)) and len(bruto) >= 7:
            return Hipotese(
                id=self._atom(bruto[0]),
                nome=self._atom(bruto[1]),
                gravidade=self._atom(bruto[2]),
                confianca=float(bruto[3]),
                situacao=self._atom(bruto[4]),
                explicacao=[self._atom(x) for x in (bruto[5] or [])],
                verificacoes=[self._atom(x) for x in (bruto[6] or [])],
            )
        texto = self._atom(bruto)
        # fallback: lista impressa
        m = re.match(
            r"\[([^,]+),\s*'?(.*?)'?\s*,\s*(media|alta|baixa),\s*([0-9.]+),\s*"
            r"(fechada|parcial),\s*\[(.*?)\],\s*\[(.*?)\]\]$",
            texto,
        )
        if not m:
            raise ValueError(f"Não foi possível interpretar hipótese: {texto!r}")
        exp = [x.strip().strip("'") for x in m.group(6).split(",") if x.strip()]
        vers = [x.strip().strip("'") for x in m.group(7).split(",") if x.strip()]
        return Hipotese(
            id=m.group(1).strip(),
            nome=m.group(2).strip().strip("'"),
            gravidade=m.group(3),
            confianca=float(m.group(4)),
            situacao=m.group(5),
            explicacao=exp,
            verificacoes=vers,
        )
