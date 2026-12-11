"""
Linha de comando da demonstração.

Uso:
    python -m etiquetas                                   (painel de vencimentos)
    python -m etiquetas painel --loja "Unidade Jardins"
    python -m etiquetas etiqueta --item 102 --modo Refrigerado
    python -m etiquetas etiqueta --item 101 --modo Descongelado \\
        --manipulacao 2026-02-08 --descongelamento 2026-03-09
    python -m etiquetas etiqueta --item 115 --tamanho 60x50   (nome que não cabe)
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date

from .encaixe import NAO_CABE, ajustar
from .loader import carregar_catalogo, carregar_etiquetas
from .validade import ValidadeInvalida, calcular
from .vencimentos import classificar, resumo_perdas

AQUI = os.path.dirname(os.path.abspath(__file__))
DATA_PADRAO = os.path.normpath(os.path.join(AQUI, "..", "..", "data"))
HOJE_DEMO = "2026-03-10"  # data fixa: o histórico de exemplo foi montado em torno dela

TITULOS = {"vencido": "VENCIDOS (tirar agora)", "hoje": "VENCEM HOJE", "proximos": "PRÓXIMOS 3 DIAS"}


def _br(d: date) -> str:
    return d.strftime("%d/%m/%Y")


def cmd_painel(args, catalogo) -> int:
    hoje = date.fromisoformat(args.hoje)
    etiquetas = carregar_etiquetas(os.path.join(args.data, "etiquetas.csv"), catalogo)
    baldes = classificar(etiquetas, hoje, loja=args.loja)
    print(f"Painel de vencimentos | {args.loja or 'todas as unidades'} | hoje {_br(hoje)}")
    for faixa, titulo in TITULOS.items():
        lista = baldes[faixa]
        print(f"\n{titulo}: {len(lista)}")
        for e in lista:
            item = catalogo[e.item_id]
            print(f"  {_br(e.vencimento)}  {item.nome:<45.45} {e.modo:<12} {e.loja}")
    perdas = resumo_perdas(etiquetas, loja=args.loja)
    print(f"\nBaixas registradas: {perdas['usado']} usado, {perdas['perda']} perda")
    return 0


def cmd_etiqueta(args, catalogo) -> int:
    item = catalogo.get(args.item)
    if item is None:
        print(f"Item {args.item} não existe no catálogo.")
        return 2
    hoje = date.fromisoformat(args.hoje)
    modo = args.modo or item.modos[0].nome
    manip = date.fromisoformat(args.manipulacao) if args.manipulacao else hoje
    desc = date.fromisoformat(args.descongelamento) if args.descongelamento else None
    try:
        calc = calcular(item, modo, manip, hoje=hoje, descongelamento=desc)
    except ValidadeInvalida as erro:
        print(f"Etiqueta bloqueada: {erro}")
        return 1

    enc = ajustar(item.nome, item.alergenos, args.tamanho)
    if enc.status == NAO_CABE:
        print(f"Etiqueta bloqueada: {enc.aviso}")
        return 1

    regra = item.modo(modo)
    largura = 40
    borda = "+" + "-" * largura + "+"
    linhas = [f"{args.loja[:26]:<26}{('1 ' + item.unidade)[:14]:>14}", ""]
    linhas += list(enc.linhas_nome) + [""]
    linhas.append(f"{modo.upper()} | Validade: {calc.dias} {'dia' if calc.dias == 1 else 'dias'}")
    manip_txt = f"Manip.: {manip:%d/%m/%y}"
    if desc:
        manip_txt += f" | Descong.: {desc:%d/%m/%y}"
    linhas.append(manip_txt)
    linhas.append(f"VENC: {_br(calc.vencimento)}")
    if item.alergenos:
        linhas.append("ALÉRGICOS: CONTÉM " + ", ".join(a.upper() for a in item.alergenos))
    if "temperatura" in enc.extras_mantidos and regra.temperatura:
        linhas.append(f"Temp.: {regra.temperatura}")
    if "codigo" in enc.extras_mantidos:
        linhas.append(f"Cód.: {item.id}")
    if "categoria" in enc.extras_mantidos:
        linhas.append(f"Categoria: {item.categoria}")
    linhas.append(f"Resp.: {args.resp}")

    print(f"Etiqueta {args.tamanho}")
    print(borda)
    for l in linhas:
        print(f"|{l[:largura]:<{largura}}|")
    print(borda)
    info = f"fonte do nome {enc.fonte_nome} mm"
    if enc.extras_removidos:
        info += ", sem " + ", ".join(enc.extras_removidos) + " por falta de espaço"
    print(f"Encaixe: {enc.status} ({info})")
    if calc.limitado_pelo_congelado:
        print("Atenção: validade encurtada pelo vencimento original do item congelado.")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Etiquetas de validade: cálculo, encaixe e painel.")
    p.add_argument("--data", default=DATA_PADRAO, help="Pasta com os CSVs.")
    p.add_argument("--hoje", default=HOJE_DEMO, help="Data de referência (AAAA-MM-DD).")
    sub = p.add_subparsers(dest="comando")

    pp = sub.add_parser("painel", help="Vencidos, vencendo hoje e próximos dias.")
    pp.add_argument("--loja", default=None)

    pe = sub.add_parser("etiqueta", help="Calcula e desenha uma etiqueta.")
    pe.add_argument("--item", required=True)
    pe.add_argument("--modo", default=None)
    pe.add_argument("--manipulacao", default=None)
    pe.add_argument("--descongelamento", default=None)
    pe.add_argument("--tamanho", default="60x60", choices=["60x60", "60x50"])
    pe.add_argument("--loja", default="Unidade Centro")
    pe.add_argument("--resp", default="Turno manhã")

    args = p.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    catalogo = carregar_catalogo(os.path.join(args.data, "itens.csv"),
                                 os.path.join(args.data, "modos.csv"))
    if args.comando == "etiqueta":
        return cmd_etiqueta(args, catalogo)
    if args.comando is None:
        args.loja = None
    return cmd_painel(args, catalogo)


if __name__ == "__main__":
    raise SystemExit(main())
