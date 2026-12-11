"""Regra central: quando o item vence.

vencimento = data de manipulação + dias do modo escolhido.

O caso que pede cuidado é o descongelado: a contagem recomeça no dia em que o
item sai do freezer, mas nunca pode passar do vencimento que ele já tinha como
congelado. Descongelar não "renova" um item.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

from .model import MODOS_VALIDOS, Item


class ValidadeInvalida(ValueError):
    """Pedido de etiqueta que não pode virar etiqueta (e o motivo, em português)."""


@dataclass(frozen=True)
class Calculo:
    vencimento: date
    dias: int
    limitado_pelo_congelado: bool = False  # o teto do congelado encurtou a validade


def somar_dias(inicio: date, dias: int) -> date:
    if not isinstance(dias, int) or dias < 0:
        raise ValidadeInvalida("Validade em dias precisa ser um número inteiro, zero ou maior.")
    return inicio + timedelta(days=dias)


def calcular(
    item: Item,
    modo: str,
    manipulacao: date,
    hoje: Optional[date] = None,
    descongelamento: Optional[date] = None,
) -> Calculo:
    """Calcula o vencimento de uma etiqueta, recusando pedidos que gerariam etiqueta errada.

    Com `hoje`, valida também o momento da impressão (nada no futuro, nada que já
    nasça vencido). Sem `hoje`, só recalcula: é o que se usa para ler o histórico.
    """
    if modo not in MODOS_VALIDOS:
        raise ValidadeInvalida(f"Modo de conservação desconhecido: {modo}.")
    regra = item.modo(modo)
    if regra is None:
        raise ValidadeInvalida(f"{item.nome} não tem validade cadastrada para o modo {modo}.")
    if hoje is not None and manipulacao > hoje:
        raise ValidadeInvalida("A data de manipulação está no futuro.")

    if modo != "Descongelado":
        if descongelamento is not None:
            raise ValidadeInvalida("Data de descongelamento só vale para o modo Descongelado.")
        venc = somar_dias(manipulacao, regra.dias)
        calc = Calculo(venc, regra.dias)
    else:
        calc = _descongelado(item, regra.dias, manipulacao, descongelamento, hoje)

    if hoje is not None and calc.vencimento < hoje:
        raise ValidadeInvalida(
            f"A etiqueta já nasceria vencida (venceu em {calc.vencimento:%d/%m/%Y})."
        )
    return calc


def _descongelado(item, dias_desc, manipulacao, descongelamento, hoje) -> Calculo:
    congelado = item.modo("Congelado")
    if congelado is None:
        raise ValidadeInvalida(f"{item.nome} não tem modo Congelado, então não há o que descongelar.")
    if descongelamento is None:
        raise ValidadeInvalida("Informe a data em que o item saiu do freezer.")
    if descongelamento < manipulacao:
        raise ValidadeInvalida("O descongelamento não pode ser antes da manipulação.")
    if hoje is not None and descongelamento > hoje:
        raise ValidadeInvalida("A data de descongelamento está no futuro.")

    teto = somar_dias(manipulacao, congelado.dias)
    if descongelamento > teto:
        raise ValidadeInvalida(
            f"O item já estava vencido no freezer (venceu em {teto:%d/%m/%Y}). Descarte, não descongele."
        )
    pelo_descongelamento = somar_dias(descongelamento, dias_desc)
    if pelo_descongelamento > teto:
        dias_reais = (teto - descongelamento).days
        return Calculo(teto, dias_reais, limitado_pelo_congelado=True)
    return Calculo(pelo_descongelamento, dias_desc)
