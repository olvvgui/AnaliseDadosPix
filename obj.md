# Objetivos do projeto

## Andamento da implementação

- Implementado: valores pagos e recebidos por município; uso PF/PJ por município e região.
- Extraído do notebook: ticket médio da base; ranking de quantidade de pagadores PF + PJ por município; rankings estaduais por valor pago, valor recebido e quantidade de pagamentos e recebimentos.
- Parcial: comparação PF/PJ e regional (há contagens de participações, faltam proporções e comparações de valores e tickets).
- Pendente: rankings municipais por valor (as tabelas atuais são alfabéticas), mapas e dashboard com filtros.
- Pendente: frequência de pagamentos por pagador usando QT_PES, sem confundir pagadores com habitantes; indicadores por habitante exigem uma base populacional.
- Pendente: saldo municipal (recebido menos pago), tickets municipais e detecção de outliers dentro de cada estado.
- Pendente: KPIs nacionais completos, com participação PF/PJ, após garantir cobertura nacional da coleta.
- Pendente na coleta: remover o limite de 500 registros com paginação validada, guardar DataBase e verificar completude e duplicatas por município/competência.
- Pendente: várias competências para análises temporais; a consulta atual solicita somente 202011.

As análises estão separadas por tema em `src/analisys/`, com execução
via `src/main.py --local` e resultados em `data/processed/analises/`.
O arquivo de exploração encontrado é `notebook/exploration.ipynb`; não há `exploration.py`.
O ticket disponível descreve a base carregada, não um total nacional validado.

## Proposta original

Com essa base de transações Pix por município, você pode definir objetivos como:

  - Mapear os estados e municípios com maior valor transacionado.
  - Comparar o uso do Pix por pessoa física (PF) e pessoa jurídica (PJ).
  - Calcular o ticket médio: valor total dividido pela quantidade de transações.
  - Identificar municípios onde o Pix é mais usado por habitantes/pagadores, usando QT_PES_*.
  - Criar um ranking de estados por valor pago, valor recebido e quantidade de transações.
  - Avaliar o equilíbrio financeiro por município: valor_recebido - valor_pago.
  - Comparar regiões brasileiras: Sul, Sudeste, Nordeste etc.
  - Encontrar outliers: municípios com volume ou ticket médio muito fora do padrão estadual.
  - Criar KPIs nacionais, como total movimentado, total de transações e participação PF/PJ.
  - Montar um dashboard com filtros por estado, região e município.

  Um objetivo central bem apresentado no projeto seria:

  > “Analisar a distribuição e o perfil de uso do Pix por município brasileiro, comparando volume financeiro, quantidade de transações e participação de pessoas físicas e jurídicas.”

  Como seu arquivo atual é de uma única competência (202011), evite conclusões de crescimento ou sazonalidade por enquanto. Para isso, baixe vários meses e inclua uma coluna DataBase.

   QT_PES significa quantidade de pessoas distintas no papel indicado:

  QT_PagadorPF       quantidade de transações feitas por PF
  QT_PES_PagadorPF   quantidade de pessoas físicas únicas que pagaram

  QT_RecebedorPJ     quantidade de transações recebidas por PJ
  QT_PES_RecebedorPJ quantidade de pessoas jurídicas únicas que receberam

  Exemplo: se uma pessoa fez 10 Pix no mês, ela aumenta QT_PagadorPF em 10, mas QT_PES_PagadorPF em apenas 1.
