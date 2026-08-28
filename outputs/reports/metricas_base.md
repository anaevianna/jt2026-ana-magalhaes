# Relatorio de metricas base — Etapa 2

_Gerado em 2026-08-27 23:36. Fonte: data/interim/*.parquet. Saida: data/processed/. Receita NAO montada aqui (Etapa 3)._

> ## AVISO IMPORTANTE — a ocupacao inferida e APENAS REFERENCIA
> 
> As metricas de ocupacao (`ocupacao_inferida`, `ocupacao_liquida`, `dias_reservados`) **nao sao a taxa de ocupacao real** dos imoveis. Elas capturam somente as reservas que **foram realizadas na janela de scraping, entre 06 e 20 de janeiro de 2025**, para datas que ja estavam publicadas no calendario em 06/jan.
> 
> A ocupacao efetiva de cada mes **pode ser bem diferente** (maior ou menor): reservas feitas antes de 06/jan ou depois de 20/jan nao aparecem, cancelamentos e novas aberturas de calendario distorcem o sinal, e meses mais distantes (mar/abr) sao subestimados porque quase nenhuma reserva para eles ocorre numa janela de 14 dias.
> 
> **Uso correto:** comparacao relativa entre perfis/bairros sob a mesma janela. **Uso incorreto:** ler estes numeros como a ocupacao anual ou mensal do imovel. A ocupacao para o calculo de retorno (Etapa 3+) vem de benchmarks de mercado, ancorados neste sinal apenas como piso comparativo.

## Avisos metodologicos

- **Janela de inferencia** = datas de estadia posteriores a ultima captura de cada listing (~ apos 2025-01-20).
- **Janeiro e parcial** (so 21-31/jan): celulas de jan tem `cobertura_parcial=True`. Metrica principal do periodo = **fev-abr**.
- Entre a 1a e a ultima captura: **4452 datas sumiram** (proxy de reserva) mas **7981 apareceram** (calendario expandiu). Por isso `ocupacao_inferida` (so sumico) e um piso ruidoso e ha tambem `ocupacao_liquida` (sumico - aparicao, pode ser negativa).
- **6 listings** tem preco mas nao tem `suburb`/`perfil` -> excluidos das metricas: 1250122800440869898, 1286394668026043637, 1314095834089788250, 1318376138623084691, 1333504785474035960, 31122806
- Linhas de `price` com data fora de jan-abr/2025 descartadas: 0
- `ocupacao` do listing-mes so e calculada com **|D1| >= 3**; `amostra_pequena` = `n_com_inferencia` < 10.
- **A janela de observacao tem ~14 dias** (06/jan -> 20/jan). So da para detectar reservas feitas nesse intervalo, para datas que ja estavam no calendario em 06/jan. Quanto mais longe o mes, menor a fracao das reservas do mes que cai nessa janela -> `ocupacao_inferida` **subestima cada vez mais** de jan p/ abr. O gradiente jan>fev>mar>abr e majoritariamente artefato da janela, nao sazonalidade real.
- **`ocupacao_liquida` nao e interpretavel em mar/abr**: nesses meses o calendario de 06/jan tinha poucas datas (|D1| pequeno) e ate 20/jan muitas foram abertas (`apareceram` >> |D1|), entao `(sumiram - apareceram)/|D1|` fica fortemente negativo por expansao de calendario, nao por 'desocupacao'. Usar `ocupacao_liquida` no maximo em jan/fev.
- Recomendacao p/ Etapa 3: comparar perfis por **jan (parcial) + fev**, e preferir `dias_reservados` (contagem absoluta na mesma janela p/ todos) a taxas de ocupacao.

## Cobertura

| mes     |   listings_ativos |   com_inferencia |
|:--------|------------------:|-----------------:|
| 2025-01 |               691 |              336 |
| 2025-02 |               916 |              596 |
| 2025-03 |               948 |              636 |
| 2025-04 |               841 |              555 |

- Listings distintos com `tem_inferencia` (qualquer mes): **667**
- Celulas `suburb x perfil x mes`: 242 | com `amostra_pequena`: 210
- Celulas `suburb x perfil` (periodo): 65 | com `amostra_pequena`: 57

## Distribuicao da ocupacao inferida por mes (listings com inferencia)

| mes     | cobertura_parcial   |   n_listings_infer |   d1_mediano |   ocup_inferida_mediana |   ocup_inferida_media |   ocup_liquida_mediana |   %_com_reserva |   dias_reservados_total |   apareceram_total |
|:--------|:--------------------|-------------------:|-------------:|------------------------:|----------------------:|-----------------------:|----------------:|------------------------:|-------------------:|
| 2025-01 | True                |                336 |            6 |                   0.333 |                 0.416 |                  0.317 |            58.9 |                     947 |                 43 |
| 2025-02 | False               |                596 |           18 |                   0.036 |                 0.214 |                  0     |            50.2 |                    2124 |                243 |
| 2025-03 | False               |                636 |           31 |                   0     |                 0.086 |                  0     |            26.4 |                    1222 |                163 |
| 2025-04 | False               |                555 |            6 |                   0     |                 0.036 |                 -2.333 |             4.7 |                     103 |               6897 |

## Bairro x perfil — periodo fev-abr (ordenado por dias reservados totais)

| suburb                  | perfil                |   n_listings |   n_com_inferencia |   diaria_mediana_periodo |   ocupacao_mediana_fevabr |   ocupacao_liquida_mediana_fevabr |   dias_reservados_mediana |   dias_reservados_total | amostra_pequena   |
|:------------------------|:----------------------|-------------:|-------------------:|-------------------------:|--------------------------:|----------------------------------:|--------------------------:|------------------------:|:------------------|
| Meia Praia              | apartamento 3q        |          327 |                264 |                  691.197 |                     0.042 |                            -0.155 |                       2   |                    1359 | False             |
| Meia Praia              | apartamento 2q        |          187 |                104 |                  483.329 |                     0.058 |                            -0.215 |                       2.5 |                     518 | False             |
| Centro                  | apartamento Studio/1q |           78 |                 71 |                  457.759 |                     0.098 |                            -0.154 |                       5   |                     446 | False             |
| Centro                  | apartamento 2q        |           65 |                 51 |                  582.838 |                     0.108 |                            -0.161 |                       6   |                     308 | False             |
| Centro                  | apartamento 3q        |           45 |                 37 |                  767.059 |                     0.021 |                            -0.217 |                       1   |                     178 | False             |
| Meia Praia              | apartamento 4q+       |           65 |                 39 |                 1143.65  |                     0     |                            -0.154 |                       0   |                     175 | False             |
| Morretes                | apartamento 2q        |           51 |                 35 |                  476.227 |                     0     |                            -0.215 |                       0   |                     144 | False             |
| Meia Praia              | apartamento Studio/1q |           28 |                 18 |                  492.644 |                     0.073 |                            -0.156 |                       4.5 |                     102 | False             |
| Morretes                | apartamento 3q        |           10 |                  9 |                  661.117 |                     0     |                            -0.23  |                       0   |                      61 | True              |
| Tabuleiro dos Oliveiras | apartamento 2q        |           12 |                  7 |                  458.9   |                     0.034 |                            -0.179 |                       2   |                      43 | True              |
| Morretes                | casa 2q               |            9 |                  7 |                  395.125 |                     0.114 |                            -0.123 |                       5   |                      38 | True              |
| Morretes                | apartamento Studio/1q |            4 |                  2 |                  445.146 |                     0.172 |                             0.052 |                      10   |                      20 | True              |
| Canto da Praia          | apartamento 2q        |            4 |                  2 |                  531.233 |                     0.146 |                             0.038 |                       9.5 |                      19 | True              |
| Centro                  | apartamento 4q+       |            5 |                  1 |                  676.287 |                     0.619 |                             0.095 |                      13   |                      13 | True              |
| Morretes                | casa 4q+              |            2 |                  2 |                 1015.26  |                     0.5   |                            -0.182 |                       5.5 |                      11 | True              |
| Casa Branca             | apartamento 2q        |           11 |                  2 |                  377.385 |                     0.076 |                            -0.098 |                       3.5 |                       7 | True              |
| Sertãozinho             | casa 4q+              |            2 |                  2 |                 2590.76  |                     0.046 |                            -0.162 |                       3   |                       6 | True              |
| Centro                  | casa 4q+              |            4 |                  2 |                 1496.42  |                     0.076 |                            -0.17  |                       2.5 |                       5 | True              |
| Alto São Bento          | apartamento 2q        |            1 |                  0 |                  188.375 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Casa Branca             | casa Studio/1q        |            2 |                  0 |                  274.5   |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Alto São Bento          | casa 4q+              |            1 |                  0 |                 2586.39  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Centro                  | outros Studio/1q      |            3 |                  0 |                  173.326 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Centro                  | casa 2q               |            2 |                  0 |                  293.28  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Centro                  | casa 3q               |            2 |                  0 |                  682.759 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Centro                  | casa Studio/1q        |            1 |                  0 |                  286.409 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Casa Branca             | apartamento 3q        |            2 |                  1 |                  435.666 |                     0     |                            -0.333 |                       0   |                       0 | True              |
| Canto da Praia          | casa Studio/1q        |            1 |                  0 |                  799.116 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Canto da Praia          | apartamento 3q        |            1 |                  1 |                  371.625 |                     0     |                            -0.4   |                       0   |                       0 | True              |
| Areal                   | casa Studio/1q        |            1 |                  0 |                  550.797 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Canto da Praia          | casa 4q+              |            1 |                  0 |                 3900     |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Canto da Praia          | casa 3q               |            2 |                  0 |                  701.968 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Alto São Bento          | casa Studio/1q        |            1 |                  0 |                  302.558 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Alto São Bento          | apartamento Studio/1q |            2 |                  0 |                  268.77  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Leopoldo Zarling        | casa Studio/1q        |            1 |                  0 |                  215.55  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Ilhota                  | casa 3q               |            2 |                  0 |                  594.027 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Ilhota                  | casa 4q+              |            1 |                  1 |                  993.575 |                     0     |                             0     |                       0   |                       0 | True              |
| Jardim Praia Mar        | casa Studio/1q        |            1 |                  0 |                  194.867 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Ilhota                  | casa 2q               |            2 |                  0 |                  291.825 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Ilhota                  | apartamento 2q        |            2 |                  0 |                  561.92  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Ilhota                  | apartamento 3q        |            1 |                  0 |                  586.531 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Ilhota                  | apartamento Studio/1q |            2 |                  0 |                  342.599 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Meia Praia              | outros Studio/1q      |           11 |                  0 |                  165.891 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Meia Praia              | outros 2q             |            1 |                  0 |                   95.424 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Meia Praia              | hotel Studio/1q       |            1 |                  0 |                  398.826 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Meia Praia              | casa Studio/1q        |            1 |                  0 |                  195     |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Meia Praia              | casa 4q+              |            3 |                  0 |                 1007.86  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Morretes                | apartamento 4q+       |            3 |                  1 |                 1116.55  |                     0     |                            -0.667 |                       0   |                       0 | True              |
| Meia Praia              | casa 3q               |            5 |                  1 |                  495.59  |                     0     |                            -0.02  |                       0   |                       0 | True              |
| Meia Praia              | casa 2q               |            3 |                  0 |                  569.444 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Morretes                | casa Studio/1q        |            2 |                  0 |                  307.251 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Morretes                | casa 3q               |            1 |                  0 |                  556.682 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Sertão do Trombudo      | casa 4q+              |            1 |                  1 |                 1202.44  |                     0     |                            -0.308 |                       0   |                       0 | True              |
| Morretes                | outros Studio/1q      |            1 |                  0 |                  121.25  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Sertão do Trombudo      | casa Studio/1q        |            2 |                  0 |                  384.23  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Sertãozinho             | casa 2q               |            1 |                  0 |                  483.43  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Sertãozinho             | casa 3q               |            1 |                  0 |                  502.667 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Sem bairro              | casa Studio/1q        |            3 |                  0 |                  700.01  |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Sertãozinho             | casa Studio/1q        |            2 |                  0 |                  273.855 |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Tabuleiro dos Oliveiras | apartamento 3q        |            4 |                  2 |                  671.828 |                     0     |                            -0.246 |                       0   |                       0 | True              |
| Tabuleiro dos Oliveiras | apartamento 4q+       |            1 |                  0 |                 1100     |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Tabuleiro dos Oliveiras | casa 4q+              |            2 |                  1 |                 1596.55  |                     0     |                            -0.326 |                       0   |                       0 | True              |
| Tabuleiro dos Oliveiras | outros Studio/1q      |            1 |                  0 |                  100     |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Várzea                  | casa 3q               |            1 |                  0 |                  700     |                   nan     |                           nan     |                     nan   |                       0 | True              |
| Várzea                  | casa 4q+              |            1 |                  1 |                 1718.23  |                     0     |                            -0.2   |                       0   |                       0 | True              |
| Várzea                  | casa Studio/1q        |            3 |                  0 |                  195.729 |                   nan     |                           nan     |                     nan   |                       0 | True              |

## Marginal por perfil (periodo fev-abr)

| perfil                |   n_listings |   n_com_inferencia |   diaria_mediana_periodo |   ocupacao_mediana_fevabr |   ocupacao_liquida_mediana_fevabr |   dias_reservados_mediana |   dias_reservados_total |
|:----------------------|-------------:|-------------------:|-------------------------:|--------------------------:|----------------------------------:|--------------------------:|------------------------:|
| apartamento 3q        |          390 |                314 |                  693.313 |                     0.027 |                            -0.168 |                         1 |                    1598 |
| apartamento 2q        |          333 |                201 |                  489.086 |                     0.062 |                            -0.197 |                         3 |                    1039 |
| apartamento Studio/1q |          114 |                 91 |                  457.759 |                     0.093 |                            -0.154 |                         5 |                     568 |
| apartamento 4q+       |           74 |                 41 |                 1068.74  |                     0     |                            -0.154 |                         0 |                     188 |
| casa 2q               |           17 |                  7 |                  373.684 |                     0.114 |                            -0.123 |                         5 |                      38 |
| casa 4q+              |           18 |                 10 |                 1318.65  |                     0     |                            -0.191 |                         0 |                      22 |
| casa 3q               |           14 |                  1 |                  578.341 |                     0     |                            -0.02  |                         0 |                       0 |
| casa Studio/1q        |           21 |                  0 |                  302.558 |                   nan     |                           nan     |                       nan |                       0 |
| hotel Studio/1q       |            1 |                  0 |                  398.826 |                   nan     |                           nan     |                       nan |                       0 |
| outros 2q             |            1 |                  0 |                   95.424 |                   nan     |                           nan     |                       nan |                       0 |
| outros Studio/1q      |           16 |                  0 |                  165.501 |                   nan     |                           nan     |                       nan |                       0 |

## Marginal por bairro (periodo fev-abr)

| suburb                  |   n_listings |   n_com_inferencia |   diaria_mediana_periodo |   ocupacao_mediana_fevabr |   ocupacao_liquida_mediana_fevabr |   dias_reservados_mediana |   dias_reservados_total |
|:------------------------|-------------:|-------------------:|-------------------------:|--------------------------:|----------------------------------:|--------------------------:|------------------------:|
| Meia Praia              |          632 |                426 |                  611.55  |                     0.037 |                            -0.168 |                         2 |                    2154 |
| Centro                  |          205 |                162 |                  553.433 |                     0.093 |                            -0.168 |                         5 |                     950 |
| Morretes                |           83 |                 56 |                  492.465 |                     0     |                            -0.215 |                         0 |                     274 |
| Tabuleiro dos Oliveiras |           20 |                 10 |                  588.36  |                     0     |                            -0.219 |                         0 |                      43 |
| Canto da Praia          |            9 |                  3 |                  655.238 |                     0     |                             0     |                         0 |                      19 |
| Casa Branca             |           15 |                  3 |                  356.733 |                     0     |                            -0.196 |                         0 |                       7 |
| Sertãozinho             |            6 |                  2 |                  493.048 |                     0.046 |                            -0.162 |                         3 |                       6 |
| Jardim Praia Mar        |            1 |                  0 |                  194.867 |                   nan     |                           nan     |                       nan |                       0 |
| Ilhota                  |           10 |                  1 |                  522.749 |                     0     |                             0     |                         0 |                       0 |
| Alto São Bento          |            5 |                  0 |                  291.429 |                   nan     |                           nan     |                       nan |                       0 |
| Areal                   |            1 |                  0 |                  550.797 |                   nan     |                           nan     |                       nan |                       0 |
| Sem bairro              |            3 |                  0 |                  700.01  |                   nan     |                           nan     |                       nan |                       0 |
| Leopoldo Zarling        |            1 |                  0 |                  215.55  |                   nan     |                           nan     |                       nan |                       0 |
| Sertão do Trombudo      |            3 |                  1 |                  388.452 |                     0     |                            -0.308 |                         0 |                       0 |
| Várzea                  |            5 |                  1 |                  450     |                     0     |                            -0.2   |                         0 |                       0 |

## Previa orientativa — NAO OFICIAL (receita so na Etapa 3)

_Ordena celulas por `dias_reservados_total x diaria_mediana` so para leitura do checkpoint. Nao vai para nenhum parquet._
| suburb     | perfil                |   n_com_inferencia |   diaria_mediana_periodo |   dias_reservados_total |   proxy_receita_total |
|:-----------|:----------------------|-------------------:|-------------------------:|------------------------:|----------------------:|
| Meia Praia | apartamento 3q        |                264 |                  691.197 |                    1359 |                939336 |
| Meia Praia | apartamento 2q        |                104 |                  483.329 |                     518 |                250364 |
| Centro     | apartamento Studio/1q |                 71 |                  457.759 |                     446 |                204160 |
| Meia Praia | apartamento 4q+       |                 39 |                 1143.65  |                     175 |                200139 |
| Centro     | apartamento 2q        |                 51 |                  582.838 |                     308 |                179514 |
| Centro     | apartamento 3q        |                 37 |                  767.059 |                     178 |                136536 |
| Morretes   | apartamento 2q        |                 35 |                  476.227 |                     144 |                 68577 |
| Meia Praia | apartamento Studio/1q |                 18 |                  492.644 |                     102 |                 50250 |

## Conferencia manual (1 listing com 3 capturas)

`airbnb_listing_id = 17294276` | suburb Meia Praia | perfil apartamento 4q+

| mes     |   n_datas_disp |   diaria_media |   d1 |   d3 |   dias_reservados |   apareceram |   ocupacao_inferida |   ocupacao_liquida | tem_inferencia   |
|:--------|---------------:|---------------:|-----:|-----:|------------------:|-------------:|--------------------:|-------------------:|:-----------------|
| 2025-01 |              2 |       1000     |    2 |    2 |                 0 |            0 |             nan     |            nan     | False            |
| 2025-02 |              7 |       1185.71  |    7 |    1 |                 6 |            0 |               0.857 |              0.857 | True             |
| 2025-03 |             31 |        979.032 |   31 |    0 |                31 |            0 |               1     |              1     | True             |
| 2025-04 |              7 |        709.286 |    0 |    7 |                 0 |            7 |             nan     |            nan     | False            |

## Arquivos gravados
- data/processed/metricas_listing_mes.parquet  (3396 linhas x 19 colunas)
- data/processed/metricas_listing_periodo.parquet  (999 linhas x 18 colunas)
- data/processed/metricas_bairro_perfil_mes.parquet  (242 linhas x 14 colunas)
- data/processed/metricas_bairro_perfil_periodo.parquet  (65 linhas x 13 colunas)
- data/processed/metricas_perfil_periodo.parquet  (11 linhas x 12 colunas)
- data/processed/metricas_bairro_periodo.parquet  (15 linhas x 12 colunas)