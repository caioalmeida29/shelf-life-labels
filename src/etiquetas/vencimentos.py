"""Painel de vencimentos e baixa com desfazer.

Faixas, comparando o vencimento com hoje:
  vencido   já passou do dia: tirar da cozinha agora
  hoje      vence hoje: usar primeiro ou descartar no fim do turno
  proximos  vence nos próximos N dias (padrão 3)
  ok        além do horizonte, não aparece no painel

Só etiquetas ativas entram. Etiqueta com baixa (usado ou perda) saiu da
geladeira e não pode continuar gritando no painel. A baixa é reversível: um
toque errado no celular não pode sumir com um pote que ainda está lá.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta

from .model import MOTIVOS_BAIXA, Etiqueta

HORIZONTE_PADRAO = 3
FAIXAS = ("vencido", "hoje", "proximos")


def faixa(vencimento: date, hoje: date, horizonte: int = HORIZONTE_PADRAO) -> str:
    if vencimento < hoje:
        return "vencido"
    if vencimento == hoje:
        return "hoje"
    if vencimento <= hoje + timedelta(days=horizonte):
        return "proximos"
    return "ok"


def classificar(etiquetas, hoje: date, loja: str | None = None, horizonte: int = HORIZONTE_PADRAO):
    """Separa as etiquetas ativas nas faixas do painel, quem vence primeiro no topo."""
    baldes = {f: [] for f in FAIXAS}
    for e in etiquetas:
        if not e.ativa or (loja and e.loja != loja):
            continue
        f = faixa(e.vencimento, hoje, horizonte)
        if f in baldes:
            baldes[f].append(e)
    for lista in baldes.values():
        lista.sort(key=lambda e: (e.vencimento, e.manipulacao, e.id))
    return baldes


def dar_baixa(etiqueta: Etiqueta, motivo: str, quando: date) -> Etiqueta:
    if motivo not in MOTIVOS_BAIXA:
        raise ValueError(f"Motivo de baixa inválido: {motivo}. Use 'usado' ou 'perda'.")
    if not etiqueta.ativa:
        raise ValueError(f"A etiqueta {etiqueta.id} já recebeu baixa ({etiqueta.baixa_motivo}).")
    return replace(etiqueta, baixa_motivo=motivo, baixa_em=quando)


def desfazer_baixa(etiqueta: Etiqueta) -> Etiqueta:
    if etiqueta.ativa:
        raise ValueError(f"A etiqueta {etiqueta.id} não tem baixa para desfazer.")
    return replace(etiqueta, baixa_motivo="", baixa_em=None)


def resumo_perdas(etiquetas, loja: str | None = None) -> dict:
    """Conta baixas por motivo. Perda é o número que a cozinha quer ver cair."""
    contagem = {m: 0 for m in MOTIVOS_BAIXA}
    for e in etiquetas:
        if e.baixa_motivo and (not loja or e.loja == loja):
            contagem[e.baixa_motivo] += 1
    return contagem
