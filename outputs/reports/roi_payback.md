# Relatorio de ROI / Payback — Etapa 4

_Gerado em 2026-08-27 23:36. Fonte: data/processed/anualizacao_* (Etapa 3) + data/interim/vivareal.parquet. Saida: data/processed/roi_*, custos_*._

> ## AVISO IMPORTANTE — a ocupacao inferida (Etapa 2) e APENAS REFERENCIA
> 
> A receita bruta vem da Etapa 3, cuja ocupacao e benchmark de mercado x fator de demanda relativo (dados de 06-20/jan/2025). A ocupacao real pode diferir bastante; ha 3 cenarios (conserv/base/otim). Payback e yield sao **medianas de mercado por celula**, nao a performance de um imovel especifico.

## Premissas de custo

- **Taxas variaveis sobre a receita bruta = 23%**: plataforma Airbnb 3% (taxa do anfitriao) + gestao Seazone 20% (inclui manutencao).
- **IPTU** = 0.15% a.a. do preco de aquisicao (o campo `yearly_iptu` do VivaReal e esparso/ruidoso e nao foi usado).
- **Condominio**: `monthly_condo_fee` vazio ou 0 -> nao informado (fora da mediana); 0 < valor <= 10 -> imputado pela mediana dos valores reais (> 10) do mesmo `suburb x perfil` (fallback bairro -> perfil -> global); valor > 10 -> mantido.
- **`cleaning_fee`** = repasse ao hospede -> neutro (nem receita nem custo).
- **NAO modelado**: agua/luz/internet, seguro, contador, ITBI/cartorio/reforma na aquisicao, vacancia alem da ocupacao de mercado, IR sobre aluguel. O payback real tende a ser **maior** que o aqui calculado.

- Celulas Airbnb sem preco de venda no VivaReal (fora do ROI): **24** — Alto São Bento·apartamento Studio/1q, Alto São Bento·casa Studio/1q, Areal·casa Studio/1q, Canto da Praia·casa Studio/1q, Casa Branca·casa Studio/1q, Centro·casa Studio/1q, Centro·outros Studio/1q, Ilhota·apartamento 2q, Jardim Praia Mar·casa Studio/1q, Leopoldo Zarling·casa Studio/1q, Meia Praia·casa 2q, Meia Praia·casa Studio/1q, Meia Praia·hotel Studio/1q, Meia Praia·outros 2q, Meia Praia·outros Studio/1q, Morretes·casa Studio/1q, Morretes·outros Studio/1q, Sem bairro·casa Studio/1q, Sertãozinho·casa 2q, Sertãozinho·casa 3q, Sertãozinho·casa 4q+, Sertãozinho·casa Studio/1q, Tabuleiro dos Oliveiras·outros Studio/1q, Várzea·casa Studio/1q

## Formulas

```
receita_liquida_anual = receita_bruta_anual x (1 - 0,23) - 12 x condo_mensal - iptu_anual
payback_meses         = preco_aquisicao / (receita_liquida_anual / 12)
yield_liquido_aa      = receita_liquida_anual / preco_aquisicao
yield_bruto_aa        = receita_bruta_anual  / preco_aquisicao   (comparacao, sem custos)
```

## Ranking — celulas CONFIAVEIS (n_air >= 10 e n_viva >= 15)

_Ordenado por payback do cenario base. `yield` em % a.a. sobre o preco de aquisicao._

| bairro · perfil                    |   n_air |   n_viva |   preco_aquis (R$) |   condo/mes (R$) | fonte_condo   | payback_anos (cons/base/otim)   |   yield_liq_base |   yield_bruto_base |
|:-----------------------------------|--------:|---------:|-------------------:|-----------------:|:--------------|:--------------------------------|-----------------:|-------------------:|
| Centro · apartamento 2q            |      47 |       89 |          1.15e+06  |              500 | celula        | 13.5 / 11.9 / 11.1              |              8.4 |               11.8 |
| Meia Praia · apartamento Studio/1q |      17 |       58 |     877500         |              728 | celula        | 15.1 / 13.1 / 11.8              |              7.6 |               11.4 |
| Morretes · apartamento 2q          |      32 |     1037 |     790000         |              350 | celula        | 16.8 / 14.7 / 13.0              |              6.8 |                9.7 |
| Centro · apartamento Studio/1q     |      69 |       22 |     890000         |              500 | celula        | 17.1 / 14.9 / 13.5              |              6.7 |                9.8 |
| Meia Praia · apartamento 2q        |      92 |      243 |          1.08e+06  |              500 | celula        | 21.4 / 18.7 / 16.4              |              5.4 |                7.9 |
| Centro · apartamento 3q            |      31 |      437 |          2.1e+06   |              687 | celula        | 22.1 / 19.3 / 17.0              |              5.2 |                7.4 |
| Meia Praia · apartamento 3q        |     247 |     1697 |          1.885e+06 |              650 | celula        | 25.6 / 22.3 / 19.6              |              4.5 |                6.6 |
| Meia Praia · apartamento 4q+       |      34 |     1405 |          3.7e+06   |             1000 | celula        | 43.5 / 37.6 / 33.0              |              2.7 |                4.1 |

## Demais celulas — INDICATIVO (amostra pequena de um dos lados)

| bairro · perfil                           |   n_air |   n_viva |   preco_aquis (R$) |   condo/mes (R$) | fonte_condo   | payback_anos (cons/base/otim)   |   yield_liq_base |   yield_bruto_base |
|:------------------------------------------|--------:|---------:|-------------------:|-----------------:|:--------------|:--------------------------------|-----------------:|-------------------:|
| Alto São Bento · casa 4q+                 |       0 |        1 |        1e+06       |              300 | bairro        | 3.5 / 3.1 / 2.8                 |             31.9 |               42.1 |
| Ilhota · apartamento Studio/1q            |       0 |        5 |   220000           |              250 | celula        | 6.7 / 5.8 / 5.2                 |             17.1 |               24.2 |
| Morretes · apartamento 3q                 |       8 |      155 |   845000           |              400 | celula        | 6.9 / 6.1 / 5.6                 |             16.4 |               22.2 |
| Sertão do Trombudo · casa Studio/1q       |       0 |        1 |   290000           |              370 | bairro        | 7.8 / 6.8 / 6.0                 |             14.7 |               21.3 |
| Várzea · casa 4q+                         |       1 |        1 |   899000           |              300 | bairro        | 7.8 / 6.9 / 6.1                 |             14.6 |               19.7 |
| Morretes · casa 2q                        |       7 |      205 |   570000           |              350 | bairro        | 8.0 / 7.1 / 6.4                 |             14.2 |               19.5 |
| Várzea · casa 3q                          |       0 |        3 |   585000           |              300 | bairro        | 8.2 / 7.2 / 6.4                 |             13.8 |               18.9 |
| Tabuleiro dos Oliveiras · apartamento 2q  |       6 |      110 |   780470           |              400 | celula        | 8.0 / 7.5 / 7.0                 |             13.4 |               18.3 |
| Tabuleiro dos Oliveiras · casa 4q+        |       1 |        1 |   999000           |              400 | bairro        | 8.6 / 7.6 / 6.8                 |             13.1 |               17.9 |
| Morretes · apartamento Studio/1q          |       2 |       50 |   624500           |              350 | celula        | 9.4 / 8.7 / 8.1                 |             11.4 |               15.9 |
| Casa Branca · apartamento 3q              |       1 |        7 |   778000           |              350 | bairro        | 10.3 / 9.4 / 8.8                |             10.6 |               14.7 |
| Tabuleiro dos Oliveiras · apartamento 3q  |       2 |       14 |   830000           |              350 | celula        | 12.2 / 10.7 / 9.5               |              9.3 |               13   |
| Morretes · casa 3q                        |       0 |      151 |   750000           |              350 | bairro        | 13.9 / 12.2 / 10.8              |              8.2 |               11.6 |
| Canto da Praia · casa 4q+                 |       0 |       11 |        6.5e+06     |              600 | celula        | 16.1 / 14.2 / 12.6              |              7   |                9.5 |
| Morretes · casa 4q+                       |       1 |       11 |        1.19e+06    |             2170 | celula        | 17.2 / 14.5 / 12.5              |              6.9 |               12   |
| Ilhota · casa 2q                          |       0 |        1 |   500000           |              905 | bairro        | 19.9 / 16.8 / 14.4              |              6   |               10.8 |
| Canto da Praia · apartamento 2q           |       2 |       14 |        1.22181e+06 |              600 | celula        | 23.6 / 20.5 / 18.1              |              4.9 |                7.3 |
| Centro · casa 3q                          |       0 |        5 |        1.58e+06    |              700 | bairro        | 24.4 / 21.2 / 18.6              |              4.7 |                7   |
| Alto São Bento · apartamento 2q           |       0 |       35 |   618710           |              300 | celula        | 27.3 / 23.7 / 20.8              |              4.2 |                6.4 |
| Centro · casa 2q                          |       0 |        3 |   599000           |              700 | bairro        | 32.8 / 27.5 / 23.4              |              3.6 |                6.7 |
| Ilhota · apartamento 3q                   |       0 |        4 |        2.025e+06   |              800 | celula        | 32.0 / 27.7 / 24.3              |              3.6 |                5.5 |
| Casa Branca · apartamento 2q              |       2 |       20 |   655000           |              350 | celula        | 32.8 / 28.3 / 24.6              |              3.5 |                5.6 |
| Canto da Praia · casa 3q                  |       0 |       16 |        2.97e+06    |              500 | celula        | 36.0 / 31.5 / 27.8              |              3.2 |                4.6 |
| Tabuleiro dos Oliveiras · apartamento 4q+ |       0 |        1 |        4.08546e+06 |              400 | bairro        | 37.9 / 33.2 / 29.4              |              3   |                4.3 |
| Centro · casa 4q+                         |       2 |        9 |        5.1988e+06  |              700 | bairro        | 45.9 / 40.0 / 35.2              |              2.5 |                3.7 |
| Sertão do Trombudo · casa 4q+             |       1 |        2 |        6.5e+06     |              370 | bairro        | 64.0 / 55.9 / 49.2              |              1.8 |                2.6 |
| Meia Praia · casa 4q+                     |       0 |        8 |        5.62e+06    |             1150 | celula        | 80.5 / 68.8 / 59.7              |              1.5 |                2.4 |
| Morretes · apartamento 4q+                |       1 |       58 |        6.17098e+06 |             1500 | celula        | 89.1 / 75.6 / 65.1              |              1.3 |                2.3 |
| Centro · apartamento 4q+                  |       1 |      434 |        3.9e+06     |             1250 | celula        | 92.0 / 77.2 / 66.0              |              1.3 |                2.4 |
| Canto da Praia · apartamento 3q           |       1 |       66 |        1.76993e+06 |              825 | celula        | 105.8 / 86.3 / 72.3             |              1.2 |                2.4 |
| Meia Praia · casa 3q                      |       1 |       11 |        1.8e+06     |             2500 | celula        | 231.1 / 138.6 / 97.4            |              0.7 |                3.3 |
| Ilhota · casa 3q                          |       0 |        3 |        5.505e+06   |              905 | bairro        | 294.8 / 234.0 / 192.2           |              0.4 |                1   |
| Ilhota · casa 4q+                         |       1 |       18 |        1.5975e+07  |             1800 | celula        | 1119.2 / 727.4 / 531.3          |              0.1 |                0.5 |

## Marginal por perfil

| perfil                |   n_viva |   preco_aquis (R$) |   condo/mes (R$) |   payback_anos_base |   yield_liq_base_% |   yield_bruto_base_% |
|:----------------------|---------:|-------------------:|-----------------:|--------------------:|-------------------:|---------------------:|
| casa 2q               |      233 |      570000        |              600 |                 7.3 |               13.6 |                 19.5 |
| apartamento Studio/1q |      163 |      750000        |              500 |                12   |                8.4 |                 12.1 |
| apartamento 2q        |     1829 |      814000        |              370 |                12.1 |                8.3 |                 11.7 |
| apartamento 3q        |     3192 |           1.8e+06  |              630 |                20.6 |                4.9 |                  7.1 |
| casa 3q               |      228 |      823646        |              475 |                21.3 |                4.7 |                  7.2 |
| apartamento 4q+       |     2313 |           3.61e+06 |             1000 |                40.6 |                2.5 |                  3.8 |
| casa Studio/1q        |        3 |           2.1e+06  |              600 |                58.8 |                1.7 |                  2.8 |
| casa 4q+              |       83 |           6.5e+06  |             1514 |                64.9 |                1.5 |                  2.6 |

## Marginal por bairro

| suburb                  |   n_viva |   preco_aquis (R$) |   condo/mes (R$) |   payback_anos_base |   yield_liq_base_% |   yield_bruto_base_% |
|:------------------------|---------:|-------------------:|-----------------:|--------------------:|-------------------:|---------------------:|
| Tabuleiro dos Oliveiras |      133 |   795366           |              400 |                 7.9 |               12.6 |                 17.3 |
| Sertãozinho             |        1 |   529360           |              400 |                11.8 |                8.5 |                 12.4 |
| Morretes                |     1667 |   770328           |              350 |                12   |                8.3 |                 11.7 |
| Alto São Bento          |       51 |   620000           |              300 |                20.5 |                4.9 |                  7.3 |
| Sem bairro              |       97 |        1.6e+06     |              455 |                21.7 |                4.6 |                  6.6 |
| Várzea                  |       36 |   650000           |              300 |                23   |                4.4 |                  6.6 |
| Canto da Praia          |      130 |        2.1215e+06  |              615 |                26.4 |                3.8 |                  5.6 |
| Sertão do Trombudo      |       20 |   766000           |              370 |                32.2 |                3.1 |                  5   |
| Meia Praia              |     3422 |        2.32547e+06 |              700 |                33.8 |                3   |                  4.5 |
| Centro                  |      999 |        2.6e+06     |              700 |                34.1 |                2.9 |                  4.4 |
| Casa Branca             |       65 |   890000           |             1100 |                34.8 |                2.9 |                  5.9 |
| Jardim Praia Mar        |      103 |   725000           |              290 |                40.6 |                2.5 |                  4   |
| Ilhota                  |       50 |        4.4753e+06  |              905 |               177.9 |                0.6 |                  1.2 |

## Cross-checks

- Melhor yield **bruto** entre as confiaveis: 11.8% a.a. Benchmark 'ate 1,4% a.m.' (Referencia Capital) ~= 16,8% a.a. -> nossas celulas ficam abaixo porque usam a **mediana** de preco de venda de Itapema (alta) e ocupacao de mercado, nao entrada barata / ocupacao de pico.
- Payback base das confiaveis: 11.9 a 37.6 anos.
- Monotonia payback otim <= base <= conserv: 1 (1 = ok).
- Celulas inviaveis (receita liquida base <= 0): 0.

## Semente da tese (Etapa 6) — compactos no Centro

- **Centro · apartamento Studio/1q**: posicao 19/41 no ranking de payback (base 14.9 anos, yield liq 6.7% a.a., preco mediano R$ 890,000) — confiavel=True
- **Centro · apartamento 2q**: posicao 13/41 no ranking de payback (base 11.9 anos, yield liq 8.4% a.a., preco mediano R$ 1,150,000) — confiavel=True
- **Meia Praia · apartamento Studio/1q**: posicao 15/41 no ranking de payback (base 13.1 anos, yield liq 7.6% a.a., preco mediano R$ 877,500) — confiavel=True
- Melhor payback geral: **Alto São Bento · casa 4q+** (3.1 anos) — confiavel=False

## Conferencia manual

- **Centro · apartamento 2q** (cenario base):
  - receita bruta anual = R$ 135,786
  - (1 - 0,23) x 135,786 = R$ 104,555
  - - 12 x condo 500 = - R$ 6,000
  - - IPTU 0.15% x 1,150,000 = - R$ 1,725
  - receita liquida anual = R$ 96,830  ->  mensal R$ 8,069
  - payback = 1,150,000 / 8,069 = **143 meses (11.9 anos)**
  - confere com a tabela: 143 meses

## Arquivos gravados
- data/processed/custos_bairro_perfil.parquet  (89 linhas x 10 colunas)
- data/processed/roi_bairro_perfil.parquet  (41 linhas x 31 colunas)
- data/processed/roi_perfil.parquet  (8 linhas x 29 colunas)
- data/processed/roi_bairro.parquet  (13 linhas x 29 colunas)