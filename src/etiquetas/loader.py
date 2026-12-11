"""Leitura do catálogo e do histórico de etiquetas em CSV, com validação."""

from __future__ import annotations

import csv
from datetime import date

from .model import MODOS_VALIDOS, MOTIVOS_BAIXA, Etiqueta, Item, Modo
from .validade import calcular


class DadoInvalido(ValueError):
    pass


def _data(texto: str, contexto: str):
    texto = (texto or "").strip()
    if not texto:
        return None
    try:
        return date.fromisoformat(texto)
    except ValueError:
        raise DadoInvalido(f"{contexto}: data inválida '{texto}' (use AAAA-MM-DD).") from None


def carregar_catalogo(caminho_itens: str, caminho_modos: str) -> dict:
    modos_por_item: dict[str, list] = {}
    with open(caminho_modos, encoding="utf-8", newline="") as f:
        for n, linha in enumerate(csv.DictReader(f), start=2):
            ctx = f"modos.csv linha {n}"
            nome = linha["modo"].strip()
            if nome not in MODOS_VALIDOS:
                raise DadoInvalido(f"{ctx}: modo desconhecido '{nome}'.")
            try:
                dias = int(linha["dias"])
            except ValueError:
                raise DadoInvalido(f"{ctx}: dias precisa ser número inteiro.") from None
            if dias < 0:
                raise DadoInvalido(f"{ctx}: dias não pode ser negativo.")
            lista = modos_por_item.setdefault(linha["item_id"].strip(), [])
            if any(m.nome == nome for m in lista):
                raise DadoInvalido(f"{ctx}: modo {nome} repetido para o item {linha['item_id']}.")
            lista.append(Modo(nome, dias, linha.get("temperatura", "").strip()))

    itens = {}
    with open(caminho_itens, encoding="utf-8", newline="") as f:
        for linha in csv.DictReader(f):
            iid = linha["id"].strip()
            modos = tuple(modos_por_item.get(iid, ()))
            if not modos:
                raise DadoInvalido(f"Item {iid} ({linha['nome']}) sem nenhum modo de conservação.")
            if any(m.nome == "Descongelado" for m in modos) and not any(m.nome == "Congelado" for m in modos):
                raise DadoInvalido(f"Item {iid} tem modo Descongelado sem ter modo Congelado.")
            alergenos = tuple(a.strip() for a in linha["alergenos"].split("|") if a.strip())
            itens[iid] = Item(iid, linha["nome"].strip(), linha["categoria"].strip(),
                              linha["unidade"].strip(), alergenos, modos)
    return itens


def carregar_etiquetas(caminho: str, catalogo: dict) -> list:
    """Lê o histórico. O vencimento é sempre recalculado pela regra, nunca lido do arquivo."""
    etiquetas = []
    with open(caminho, encoding="utf-8", newline="") as f:
        for n, linha in enumerate(csv.DictReader(f), start=2):
            ctx = f"etiquetas.csv linha {n}"
            item = catalogo.get(linha["item_id"].strip())
            if item is None:
                raise DadoInvalido(f"{ctx}: item {linha['item_id']} não existe no catálogo.")
            manip = _data(linha["manipulacao"], ctx)
            desc = _data(linha["descongelamento"], ctx)
            motivo = linha["baixa_motivo"].strip()
            if motivo and motivo not in MOTIVOS_BAIXA:
                raise DadoInvalido(f"{ctx}: motivo de baixa desconhecido '{motivo}'.")
            calc = calcular(item, linha["modo"].strip(), manip, descongelamento=desc)
            etiquetas.append(Etiqueta(
                id=linha["id"].strip(), item_id=item.id, loja=linha["loja"].strip(),
                modo=linha["modo"].strip(), manipulacao=manip, vencimento=calc.vencimento,
                resp=linha["resp"].strip(), descongelamento=desc,
                baixa_motivo=motivo, baixa_em=_data(linha["baixa_em"], ctx),
            ))
    return etiquetas
