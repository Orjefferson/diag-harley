"""Sessões em memória: sinais acumulados e contagem de perguntas."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


MAX_PERGUNTAS = 3


@dataclass
class Sessao:
    id: str
    sinais: Dict[str, str] = field(default_factory=dict)  # id -> presente|ausente
    perguntas_feitas: int = 0
    estado: str = "coletando"
    ultimo: Optional[dict] = None

    def fundir(self, presentes: List[str], ausentes: List[str]) -> None:
        for sid in presentes:
            self.sinais[sid] = "presente"
        for sid in ausentes:
            self.sinais[sid] = "ausente"

    def definir_sinal(self, sinal_id: str, valor: str) -> None:
        if valor not in {"presente", "ausente"}:
            raise ValueError("valor deve ser presente ou ausente")
        self.sinais[sinal_id] = valor

    def remover_sinal(self, sinal_id: str) -> bool:
        if sinal_id not in self.sinais:
            return False
        del self.sinais[sinal_id]
        return True

    def listas(self) -> tuple[List[str], List[str]]:
        presentes = [s for s, v in self.sinais.items() if v == "presente"]
        ausentes = [s for s, v in self.sinais.items() if v == "ausente"]
        return presentes, ausentes

    def pode_perguntar(self) -> bool:
        return self.perguntas_feitas < MAX_PERGUNTAS

    def registrar_pergunta(self) -> None:
        self.perguntas_feitas += 1


class RepositorioSessoes:
    def __init__(self) -> None:
        self._itens: Dict[str, Sessao] = {}

    def criar(self) -> Sessao:
        sessao = Sessao(id=str(uuid.uuid4()))
        self._itens[sessao.id] = sessao
        return sessao

    def obter(self, sessao_id: str) -> Optional[Sessao]:
        return self._itens.get(sessao_id)
