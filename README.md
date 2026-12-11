# Etiquetas de Validade

[![testes](https://github.com/caioalmeida29/shelf-life-labels/actions/workflows/testes.yml/badge.svg)](https://github.com/caioalmeida29/shelf-life-labels/actions/workflows/testes.yml)

Ferramenta de etiquetas de validade para a cozinha de restaurante. Quem
manipula um preparo escolhe o item e o modo de conservação, a validade sai
calculada, a etiqueta térmica é impressa no tamanho certo e o pote entra num
painel que mostra o que venceu, o que vence hoje e o que vence nos próximos
dias.

**[▶ Ver demonstração ao vivo](https://caioalmeida29.github.io/shelf-life-labels/app/)**
(abre no navegador, nada para instalar; os atalhos "nome longo", "nome que não
cabe" e "descongelado no limite" mostram as regras em 1 clique)

## O problema que resolve

Na etiqueta escrita à mão, a validade depende da conta de cabeça de quem está
no turno, a letra nem sempre é legível e não existe visão do conjunto: ninguém
sabe o que vence hoje sem abrir cada geladeira. A ferramenta tira a conta da
mão da pessoa (a validade vem do cadastro do item), padroniza a etiqueta e
transforma as etiquetas impressas numa lista de trabalho por urgência.

![Prévia da etiqueta](docs/screenshots/tela-imprimir.png)

## Como funciona

1. Escolha a unidade e o item. A tela só oferece os modos de conservação
   cadastrados para aquele item (um arroz cozido não tem opção "congelado").
2. Informe a data de manipulação. Para item descongelado, informe também
   quando ele saiu do freezer.
3. A prévia mostra a etiqueta no tamanho real (60x60 ou 60x50 mm) e o
   vencimento calculado. Se algo impede a etiqueta, o botão trava e a tela
   explica o motivo.
4. Imprimir registra a etiqueta no painel de vencimentos.
5. No painel, cada pote recebe baixa como "usado" ou "perda". Baixa errada se
   desfaz com um toque.

## Principais funcionalidades

- Validade por modo de conservação (ambiente, refrigerado, congelado,
  descongelado), configurada por item.
- Descongelado conta a partir da saída do freezer, mas nunca passa do
  vencimento que o item já tinha como congelado.
- Bloqueia etiqueta que nasceria vencida, data no futuro e modo não
  cadastrado.
- Encaixe automático: o nome encolhe até um piso legível; se ainda faltar
  espaço, saem primeiro os campos extras (categoria, código, temperatura).
  Nome, validade, VENC e alérgenos nunca saem.
- Nome que não cabe nem no piso gera aviso e trava a impressão, em vez de
  cortar o texto em silêncio.
- Alérgenos em destaque, no formato "ALÉRGICOS: CONTÉM ...".
- Painel de vencimentos por unidade: vencidos, vencem hoje e próximos 3 dias,
  quem vence primeiro no topo.
- Baixa com motivo (usado ou perda) e desfazer.
- Impressão no tamanho físico da etiqueta (`@page` em milímetros), com
  cópias.
- Interface responsiva: o painel funciona no celular, perto da geladeira.

## Experimente (sem instalar nada)

- **Online:** [demonstração ao vivo](https://caioalmeida29.github.io/shelf-life-labels/app/).
- **Local:** clone o repositório e abra `app/index.html` no navegador (dois
  cliques no arquivo; funciona offline).

O exemplo é montado em torno do dia em que a demo é aberta, então o painel
sempre tem itens vencidos, vencendo hoje e nos próximos dias. Para fixar a
data, use `?hoje=2026-03-10` no fim do endereço. Etiquetas impressas e baixas
ficam guardadas só no seu navegador; "Restaurar dados de exemplo", na aba
Catálogo, volta ao início.

## Mais telas

**Painel de vencimentos, com baixa e desfazer:**

![Painel de vencimentos](docs/screenshots/tela-vencimentos.png)

**Descongelado no limite: a validade é cortada pelo vencimento original do
congelado.**

![Descongelado no limite](docs/screenshots/tela-descongelado.png)

**Nome que não cabe na etiqueta 60x50: aviso e impressão travada.**

![Nome que não cabe](docs/screenshots/tela-nome-nao-cabe.png)

**Catálogo com validade por modo de conservação:**

![Catálogo](docs/screenshots/tela-catalogo.png)

**No celular:**

<img src="docs/screenshots/tela-mobile.png" width="320" alt="Versão mobile">

## Para quem quiser aprofundar

As regras também existem isoladas em Python, com CLI e testes:

```bash
PYTHONPATH=src python -m etiquetas                                    # painel de vencimentos
PYTHONPATH=src python -m etiquetas painel --loja "Unidade Jardins"
PYTHONPATH=src python -m etiquetas etiqueta --item 102 --modo Refrigerado
PYTHONPATH=src python -m etiquetas etiqueta --item 101 --modo Descongelado \
    --manipulacao 2026-02-08 --descongelamento 2026-03-09           # validade cortada
PYTHONPATH=src python -m etiquetas etiqueta --item 115 --tamanho 60x50  # não cabe
PYTHONPATH=src python -m unittest discover -s tests -v                # 33 testes
```

Os testes cobrem as bordas que fazem a etiqueta ser confiável: virada de mês e
de ano, fevereiro bissexto, descongelado cortado pelo congelado, item vencido
no freezer, etiqueta que nasceria vencida, nome que encolhe antes de perder
campos, ordem de retirada dos extras, nome que cabe numa etiqueta e não na
outra, baixa e desfazer, e catálogo inconsistente recusado na leitura. Um
teste confere que a prévia do app (`app/motor.js`) usa a mesma régua de
encaixe do motor Python. O racional de cada regra está em
[`docs/design.md`](docs/design.md).

No Windows PowerShell, use `$env:PYTHONPATH="src"` antes dos comandos.

```
shelf-life-labels/
├─ app/                ← a ferramenta (abra index.html)
├─ src/etiquetas/      ← motor de regras em Python, com CLI
├─ data/               ← catálogo, modos de conservação e etiquetas em CSV
├─ tests/              ← unittest (stdlib), 33 testes
└─ docs/               ← design.md e screenshots
```

## Nota

Reconstrução demonstrativa, com dados 100% fictícios, de uma ferramenta
profissional real utilizada pelas cozinhas de uma rede de restaurantes. O
sistema real tem login por perfil, várias unidades por franqueador, cadastro
editável e uma ponte local para a impressora térmica; a regra de validade e de
encaixe é a mesma.
