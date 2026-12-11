"""Regra de "cabe na etiqueta".

A etiqueta térmica tem tamanho fixo (60x60 ou 60x50 mm). O que precisa caber,
em ordem de prioridade:

1. O núcleo legal: nome, modo e validade, manipulação, VENC, alérgenos e
   responsável. Nunca sai da etiqueta.
2. Os extras: categoria, código do item e temperatura. Saem um a um, nessa
   ordem, se faltar espaço.

Antes de tirar qualquer extra, o nome encolhe em passos até um piso legível.
Se nem o núcleo couber com o nome no piso, o resultado é NAO_CABE: a tela avisa
e pede um nome mais curto. A etiqueta nunca é cortada em silêncio.

A largura do texto é estimada (largura média por caractere), não medida. É a
mesma regra usada pelo app, para a prévia e o motor concordarem.
"""

from __future__ import annotations

from dataclasses import dataclass

OK = "ok"
AJUSTADO = "ajustado"
NAO_CABE = "nao_cabe"

# Dimensões úteis (mm), descontada a margem de 2 mm de cada lado. A etiqueta
# mais baixa aceita só 2 linhas de nome: a terceira empurraria o VENC para fora
# do campo de visão de quem bate o olho no pote.
TAMANHOS = {
    "60x60": {"largura": 56.0, "altura": 56.0, "max_linhas_nome": 3},
    "60x50": {"largura": 56.0, "altura": 46.0, "max_linhas_nome": 2},
}

FONTES_NOME = (6.0, 5.2, 4.5, 3.8, 3.2)  # mm, do maior ao piso legível
ALTURA_LINHA = 1.18  # multiplicador da fonte
LARGURA_CHAR = 0.68  # largura média de uma letra maiúscula, em fração da fonte

FONTE_TEXTO = 2.6  # linhas comuns da etiqueta
ALTURA_CABECALHO = 3.6
ALTURA_VENC = 5.4  # linha do VENC, em destaque
LINHAS_NUCLEO = 3  # modo/validade, manipulação, responsável
ORDEM_SACRIFICIO = ("categoria", "codigo", "temperatura")


@dataclass(frozen=True)
class Encaixe:
    status: str
    fonte_nome: float
    linhas_nome: tuple
    extras_mantidos: tuple
    extras_removidos: tuple
    altura_usada: float
    aviso: str = ""


def quebrar(texto: str, largura_mm: float, fonte_mm: float) -> tuple | None:
    """Quebra o texto em linhas que cabem na largura. None se uma palavra sozinha não cabe."""
    max_chars = int(largura_mm // (fonte_mm * LARGURA_CHAR))
    linhas, atual = [], ""
    for palavra in texto.split():
        if len(palavra) > max_chars:
            return None
        candidata = f"{atual} {palavra}".strip()
        if len(candidata) <= max_chars:
            atual = candidata
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return tuple(linhas)


def _linhas_alergenos(alergenos, largura) -> int:
    if not alergenos:
        return 0
    texto = "ALÉRGICOS: CONTÉM " + ", ".join(a.upper() for a in alergenos)
    linhas = quebrar(texto, largura, FONTE_TEXTO)
    return len(linhas) if linhas else 99


def ajustar(nome: str, alergenos=(), tamanho: str = "60x60") -> Encaixe:
    if tamanho not in TAMANHOS:
        raise ValueError(f"Tamanho de etiqueta desconhecido: {tamanho}.")
    nome = " ".join(str(nome or "").split()).upper()
    if not nome:
        raise ValueError("O item precisa de um nome para virar etiqueta.")

    dim = TAMANHOS[tamanho]
    linha = FONTE_TEXTO * ALTURA_LINHA
    nucleo = (
        ALTURA_CABECALHO
        + ALTURA_VENC
        + LINHAS_NUCLEO * linha
        + _linhas_alergenos(alergenos, dim["largura"]) * linha
    )

    # Ordem de tentativa: primeiro encolhe o nome com todos os extras; só depois
    # começa a tirar extras, e a cada extra retirado tenta de novo da maior fonte.
    for n_removidos in range(len(ORDEM_SACRIFICIO) + 1):
        removidos = ORDEM_SACRIFICIO[:n_removidos]
        mantidos = tuple(e for e in ORDEM_SACRIFICIO if e not in removidos)
        for fonte in FONTES_NOME:
            linhas = quebrar(nome, dim["largura"], fonte)
            if linhas is None or len(linhas) > dim["max_linhas_nome"]:
                continue
            altura = nucleo + len(linhas) * fonte * ALTURA_LINHA + len(mantidos) * linha
            if altura <= dim["altura"]:
                status = OK if (fonte == FONTES_NOME[0] and not removidos) else AJUSTADO
                return Encaixe(status, fonte, linhas, mantidos, removidos, round(altura, 1))

    # Não coube: devolve o nome quebrado na menor fonte, para a prévia mostrar
    # o que entra e o que sobra, e o aviso diz o porquê em número.
    piso = FONTES_NOME[-1]
    linhas = quebrar(nome, dim["largura"], piso)
    if linhas is None:
        motivo = "tem uma palavra que não cabe numa linha nem com a menor fonte legível"
        linhas = ()
    else:
        motivo = (f"precisa de {len(linhas)} linhas mesmo com a menor fonte legível, "
                  f"e esta etiqueta comporta {dim['max_linhas_nome']} para o VENC ficar à vista")
    return Encaixe(
        NAO_CABE,
        piso,
        linhas,
        (),
        ORDEM_SACRIFICIO,
        0.0,
        aviso=(
            f"O nome não cabe na etiqueta {tamanho}: {motivo}. "
            "Cadastre um nome mais curto ou use a etiqueta maior."
        ),
    )
