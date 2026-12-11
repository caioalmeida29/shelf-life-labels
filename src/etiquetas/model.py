"""Estruturas de dados: item do catálogo, modo de conservação e etiqueta impressa."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional

MODOS_VALIDOS = ("Ambiente", "Refrigerado", "Congelado", "Descongelado")
MOTIVOS_BAIXA = ("usado", "perda")


@dataclass(frozen=True)
class Modo:
    """Uma forma de conservar o item, com a validade em dias naquela condição."""

    nome: str
    dias: int
    temperatura: str = ""


@dataclass(frozen=True)
class Item:
    """Insumo ou preparo cadastrado no catálogo da cozinha."""

    id: str
    nome: str
    categoria: str
    unidade: str
    alergenos: tuple = ()
    modos: tuple = ()  # tupla de Modo

    def modo(self, nome: str) -> Optional[Modo]:
        for m in self.modos:
            if m.nome == nome:
                return m
        return None


@dataclass(frozen=True)
class Etiqueta:
    """Registro de uma etiqueta impressa. A baixa diz se o pote ainda está na cozinha."""

    id: str
    item_id: str
    loja: str
    modo: str
    manipulacao: date
    vencimento: date
    resp: str = ""
    descongelamento: Optional[date] = None
    baixa_motivo: str = ""
    baixa_em: Optional[date] = None
    criado_em: str = field(default="", compare=False)

    @property
    def ativa(self) -> bool:
        return not self.baixa_motivo
