# Desenho: da etiqueta à mão a uma regra confiável

## O ponto de partida

Numa cozinha de restaurante, todo preparo que vai para a geladeira ou para o
freezer precisa de etiqueta com data de manipulação e vencimento. Feita à mão,
ela depende de três coisas frágeis: a pessoa lembrar quantos dias aquele item
dura naquele modo, fazer a conta certa na virada do mês e escrever de forma
legível. E mesmo quando tudo dá certo, a informação fica presa no pote: não
existe uma lista do que vence hoje.

## O que a ferramenta faz

1. **Guarda a validade no cadastro**, por item e por modo de conservação. Quem
   está no turno escolhe, não calcula.
2. **Calcula o vencimento e recusa pedidos errados** antes de virar etiqueta.
3. **Encaixa a etiqueta no papel** de tamanho fixo sem perder o que é
   obrigatório.
4. **Transforma as etiquetas impressas num painel** por urgência, com baixa
   reversível.

## As decisões de regra (onde mora o cuidado)

**Descongelar não renova a validade.** A decisão mais importante. Um item
descongelado ganha uma validade curta a partir do dia em que saiu do freezer,
mas essa conta nunca pode passar do vencimento que ele já tinha como
congelado. Sem esse teto, um frango congelado há 29 dias e descongelado no 29º
dia ganharia mais dois dias de vida que não tem. Quando o teto corta a
validade, a tela avisa, para a pessoa entender por que a data ficou menor do
que o normal. Item que já estava vencido no freezer não pode ser descongelado:
a ferramenta manda descartar.

**Só modos cadastrados.** A tela só oferece os modos de conservação que o item
tem no catálogo. Descongelado exige que o item tenha modo congelado, e o
catálogo que viola isso é recusado na leitura. A regra mora no cadastro, não
na memória de quem imprime.

**Etiqueta que nasceria vencida não é impressa.** Se a manipulação foi há
tanto tempo que o vencimento já passou, imprimir seria registrar uma etiqueta
mentirosa. Data de manipulação ou de descongelamento no futuro também bloqueia.
Vencer hoje ainda imprime: o item pode ser usado até o fim do dia.

**O núcleo legal nunca sai da etiqueta.** Nome, modo e validade, manipulação,
VENC, alérgenos e responsável são o mínimo que a etiqueta precisa ter. Os
extras (categoria, código, temperatura) ajudam, mas são negociáveis.

**O nome encolhe antes de qualquer campo sair.** Um nome longo primeiro desce
de fonte, em passos, até um piso legível. Só se ainda faltar espaço os extras
saem, sempre na mesma ordem (categoria, depois código, depois temperatura), e a
cada extra retirado o nome tenta voltar para a maior fonte possível. A
etiqueta baixa (60x50) aceita no máximo duas linhas de nome, para o VENC não
ser empurrado para longe do olhar.

**Não cabe é aviso, nunca corte silencioso.** Se nem com o nome no piso e sem
nenhum extra a etiqueta fecha, a ferramenta diz isso e trava a impressão. Uma
etiqueta com o nome cortado no meio é pior do que nenhuma: parece certa.

**A largura do texto é estimada, de propósito conservadora.** O motor não mede
a fonte: usa uma largura média por letra maiúscula, calibrada um pouco acima
da real. Assim a mesma regra roda no Python e no navegador, dá o mesmo
resultado nos dois, e o erro, quando existe, é sobrar espaço, nunca faltar. Um
teste confere que as constantes dos dois lados são iguais.

**O vencimento é recalculado, nunca confiado.** Ao ler o histórico, o
vencimento é sempre recalculado a partir do item, do modo e das datas. Um
arquivo editado à mão não consegue produzir um vencimento que a regra não
daria.

**Baixa é reversível.** No celular, perto da geladeira, toque errado acontece.
A baixa tira o item do painel na hora, mas pode ser desfeita (pelo aviso que
aparece logo depois ou pela lista de baixas recentes), e o item volta
exatamente como estava. Baixa tem motivo: "usado" ou "perda". Perda é o número
que a cozinha quer ver cair.

## Datas sem fuso

Validade de cozinha é contada em dias de calendário, não em horas. Todas as
contas usam datas puras (sem hora), o que deixa virada de mês, de ano e
fevereiro bissexto por conta do calendário, e os testes cobrem essas bordas.

## O catálogo como configuração

Itens, modos de conservação, dias de validade e alérgenos vivem em arquivos de
dados, não no código. Mudar a validade de um preparo é editar uma linha do
catálogo; o motor não muda.
