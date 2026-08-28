# Relatorio de anualizacao — Etapa 3

_Gerado em 2026-08-27 23:36. Fonte: data/processed/metricas_* (Etapa 2). Saida: data/processed/anualizacao_*._

> ## AVISO IMPORTANTE — a ocupacao inferida (Etapa 2) e APENAS REFERENCIA
> 
> A projecao **nao** usa a ocupacao observada como nivel. O nivel de ocupacao vem de benchmarks de mercado (`PREMISSAS_OCUPACAO`). Os dados de 06-20/jan/2025 entram so como `fator_demanda` relativo entre perfis/bairros. A ocupacao real pode diferir bastante das premissas; por isso ha 3 cenarios.

## Premissas sazonais

**Bandas:** alta = dez, jan, fev · ombro = mar, nov · baixa = abr–out.

|   mes_num | mes   | banda   |   dias_no_mes |   indice_preco |   ocup_conserv |   ocup_base |   ocup_otim |
|----------:|:------|:--------|--------------:|---------------:|---------------:|------------:|------------:|
|         1 | jan   | alta    |            31 |           1    |            0.7 |        0.8  |        0.9  |
|         2 | fev   | alta    |            28 |           0.94 |            0.7 |        0.8  |        0.9  |
|         3 | mar   | ombro   |            31 |           0.82 |            0.5 |        0.55 |        0.62 |
|         4 | abr   | baixa   |            30 |           0.69 |            0.4 |        0.45 |        0.5  |
|         5 | mai   | baixa   |            31 |           0.62 |            0.4 |        0.45 |        0.5  |
|         6 | jun   | baixa   |            30 |           0.58 |            0.4 |        0.45 |        0.5  |
|         7 | jul   | baixa   |            31 |           0.66 |            0.4 |        0.45 |        0.5  |
|         8 | ago   | baixa   |            31 |           0.58 |            0.4 |        0.45 |        0.5  |
|         9 | set   | baixa   |            30 |           0.6  |            0.4 |        0.45 |        0.5  |
|        10 | out   | baixa   |            31 |           0.66 |            0.4 |        0.45 |        0.5  |
|        11 | nov   | ombro   |            30 |           0.8  |            0.5 |        0.55 |        0.62 |
|        12 | dez   | alta    |            31 |           1    |            0.7 |        0.8  |        0.9  |

**Fontes das premissas de ocupacao:** ABIH-SC (~72% de media hoteleira, picos de 95%; ~45% na baixa mai–ago), dados de aluguel por temporada em Itapema/Floripa (92–97% no pico), Secretaria de Turismo de Itapema. **Indice de preco:** jan–abr = mediana observada nos dados (fev 0.94 · mar 0.82 · abr 0.69 vs jan); mai–dez extrapolado com piso de baixa ~0.58 (~42% de desconto vs janeiro) e leve alta em julho (ferias de inverno).

## Fator de demanda

`fator_demanda = clip( media(dias_reservados jan+fev da celula) / MEDIANA_GLOBAL, 0.6, 1.4 )`, com **MEDIANA_GLOBAL = 3.45** (mediana da demanda entre celulas com n_com_inferencia >= 10). Celula sem nenhum listing com inferencia jan+fev -> `fator_demanda = 1,0` e `sem_sinal_demanda = True`. Ocupacao mensal e depois limitada a [0.10, 0.97].

## Receita anual projetada — celulas CONFIAVEIS (n_com_inferencia >= 10)

_Estas sao as combinacoes com amostra suficiente para o fator de demanda. Receita **bruta** de diarias (sem custos, sem cleaning_fee). O ROI/payback vem na Etapa 4._

| suburb     | perfil                |   n_listings |   n_com_inferencia | confianca   |   diaria_base | fonte_diaria_base   |   fator_demanda | receita_anual_base_(n)     | faixa_conserv_otim   |   share_4meses |
|:-----------|:----------------------|-------------:|-------------------:|:------------|--------------:|:--------------------|----------------:|:---------------------------|:---------------------|---------------:|
| Centro     | apartamento 3q        |           45 |                 31 | alta        |       917.857 | janeiro             |           1.076 | 156,256 (n=45, conf=alta)  | 138,467 – 175,021    |          0.535 |
| Meia Praia | apartamento 4q+       |           65 |                 34 | alta        |      1584.62  | janeiro             |           0.6   | 150,446 (n=65, conf=alta)  | 133,319 – 168,513    |          0.535 |
| Centro     | apartamento 2q        |           65 |                 47 | alta        |       704.708 | janeiro             |           1.222 | 135,786 (n=65, conf=alta)  | 120,742 – 144,543    |          0.533 |
| Meia Praia | apartamento 3q        |          327 |                247 | alta        |       845.615 | janeiro             |           0.924 | 123,656 (n=327, conf=alta) | 109,579 – 138,506    |          0.535 |
| Meia Praia | apartamento Studio/1q |           28 |                 17 | media       |       560     | janeiro             |           1.129 | 100,004 (n=28, conf=media) | 88,619 – 109,753     |          0.535 |
| Centro     | apartamento Studio/1q |           78 |                 69 | alta        |       484.833 | janeiro             |           1.135 | 87,101 (n=78, conf=alta)   | 77,185 – 95,343      |          0.535 |
| Meia Praia | apartamento 2q        |          187 |                 92 | alta        |       622.042 | janeiro             |           0.864 | 85,043 (n=187, conf=alta)  | 75,362 – 95,256      |          0.535 |
| Morretes   | apartamento 2q        |           51 |                 32 | alta        |       560.733 | janeiro             |           0.865 | 76,721 (n=51, conf=alta)   | 67,987 – 85,935      |          0.535 |

## Demais celulas (n_com_inferencia < 10) — INDICATIVO, nao conclusivo

_Amostra pequena: a diaria vem de poucos listings e o fator de demanda e fraco ou ausente (`sem sinal` = fator 1,0). Ler so como ordem de grandeza._

| suburb                  | perfil                |   n_listings |   n_com_inferencia | confianca   |   diaria_base | fonte_diaria_base    |   fator_demanda | receita_anual_base_(n)               | faixa_conserv_otim   |   share_4meses |
|:------------------------|:----------------------|-------------:|-------------------:|:------------|--------------:|:---------------------|----------------:|:-------------------------------------|:---------------------|---------------:|
| Canto da Praia          | casa 4q+              |            1 |                  0 | baixa       |      3900     | janeiro              |           1     | 617,120 (n=1, conf=baixa, sem sinal) | 546,866 – 691,230    |          0.535 |
| Alto São Bento          | casa 4q+              |            1 |                  0 | baixa       |      2659.57  | fevereiro_reescalada |           1     | 420,840 (n=1, conf=baixa, sem sinal) | 372,931 – 471,379    |          0.535 |
| Sertãozinho             | casa 4q+              |            2 |                  2 | baixa       |      2621.9   | janeiro              |           0.871 | 361,194 (n=2, conf=baixa)            | 320,074 – 404,569    |          0.535 |
| Meia Praia              | casa 2q               |            3 |                  0 | baixa       |      1436.25  | janeiro              |           1     | 227,266 (n=3, conf=baixa, sem sinal) | 201,394 – 254,559    |          0.535 |
| Centro                  | casa 4q+              |            4 |                  2 | baixa       |      2000     | janeiro              |           0.6   | 189,883 (n=4, conf=baixa)            | 168,266 – 212,686    |          0.535 |
| Morretes                | apartamento 3q        |           10 |                  8 | baixa       |      1022.39  | janeiro              |           1.161 | 187,792 (n=10, conf=baixa)           | 166,414 – 203,597    |          0.535 |
| Tabuleiro dos Oliveiras | casa 4q+              |            2 |                  1 | baixa       |      1881.34  | janeiro              |           0.6   | 178,618 (n=2, conf=baixa)            | 158,283 – 200,068    |          0.535 |
| Várzea                  | casa 4q+              |            1 |                  1 | baixa       |      1861.94  | janeiro              |           0.6   | 176,775 (n=1, conf=baixa)            | 156,651 – 198,004    |          0.535 |
| Tabuleiro dos Oliveiras | apartamento 4q+       |            1 |                  0 | baixa       |      1100     | janeiro              |           1     | 174,060 (n=1, conf=baixa, sem sinal) | 154,244 – 194,962    |          0.535 |
| Sertão do Trombudo      | casa 4q+              |            1 |                  1 | baixa       |      1785.71  | janeiro              |           0.6   | 169,539 (n=1, conf=baixa)            | 150,238 – 189,898    |          0.535 |
| Tabuleiro dos Oliveiras | apartamento 2q        |           12 |                  6 | baixa       |       687.143 | janeiro              |           1.4   | 143,120 (n=12, conf=baixa)           | 134,287 – 152,904    |          0.505 |
| Morretes                | casa 4q+              |            2 |                  1 | baixa       |      1500     | janeiro              |           0.6   | 142,412 (n=2, conf=baixa)            | 126,200 – 159,515    |          0.535 |
| Morretes                | apartamento 4q+       |            3 |                  1 | baixa       |      1490     | janeiro              |           0.6   | 141,463 (n=3, conf=baixa)            | 125,358 – 158,451    |          0.535 |
| Canto da Praia          | casa Studio/1q        |            1 |                  0 | baixa       |       875.562 | janeiro              |           1     | 138,546 (n=1, conf=baixa, sem sinal) | 122,773 – 155,183    |          0.535 |
| Canto da Praia          | casa 3q               |            2 |                  0 | baixa       |       859.974 | janeiro              |           1     | 136,079 (n=2, conf=baixa, sem sinal) | 120,587 – 152,420    |          0.535 |
| Meia Praia              | casa 4q+              |            3 |                  0 | baixa       |       852.562 | janeiro              |           1     | 134,906 (n=3, conf=baixa, sem sinal) | 119,548 – 151,107    |          0.535 |
| Casa Branca             | apartamento 3q        |            2 |                  1 | baixa       |       572.706 | janeiro              |           1.306 | 114,565 (n=2, conf=baixa)            | 104,871 – 122,171    |          0.52  |
| Morretes                | casa 2q               |            9 |                  7 | baixa       |       621.862 | janeiro              |           1.132 | 111,368 (n=9, conf=baixa)            | 98,690 – 122,073     |          0.535 |
| Ilhota                  | apartamento 3q        |            1 |                  0 | baixa       |       703     | janeiro              |           1     | 111,240 (n=1, conf=baixa, sem sinal) | 98,576 – 124,599     |          0.535 |
| Várzea                  | casa 3q               |            1 |                  0 | baixa       |       700     | janeiro              |           1     | 110,765 (n=1, conf=baixa, sem sinal) | 98,155 – 124,067     |          0.535 |
| Meia Praia              | hotel Studio/1q       |            1 |                  0 | baixa       |       700     | janeiro              |           1     | 110,765 (n=1, conf=baixa, sem sinal) | 98,155 – 124,067     |          0.535 |
| Centro                  | casa 3q               |            2 |                  0 | baixa       |       700     | janeiro              |           1     | 110,765 (n=2, conf=baixa, sem sinal) | 98,155 – 124,067     |          0.535 |
| Tabuleiro dos Oliveiras | apartamento 3q        |            4 |                  2 | baixa       |       780.431 | janeiro              |           0.871 | 107,512 (n=4, conf=baixa)            | 95,273 – 120,423     |          0.535 |
| Sem bairro              | casa Studio/1q        |            3 |                  0 | baixa       |       668.318 | janeiro              |           1     | 105,752 (n=3, conf=baixa, sem sinal) | 93,713 – 118,452     |          0.535 |
| Morretes                | apartamento Studio/1q |            4 |                  2 | baixa       |       477.591 | janeiro              |           1.4   | 99,474 (n=4, conf=baixa)             | 93,334 – 106,274     |          0.505 |
| Ilhota                  | apartamento 2q        |            2 |                  0 | baixa       |       588.892 | janeiro              |           1     | 93,184 (n=2, conf=baixa, sem sinal)  | 82,576 – 104,374     |          0.535 |
| Centro                  | apartamento 4q+       |            5 |                  1 | baixa       |       976.125 | janeiro              |           0.6   | 92,675 (n=5, conf=baixa)             | 82,125 – 103,804     |          0.535 |
| Canto da Praia          | apartamento 2q        |            4 |                  2 | baixa       |       518     | janeiro              |           1.088 | 89,200 (n=4, conf=baixa)             | 79,045 – 99,480      |          0.535 |
| Areal                   | casa Studio/1q        |            1 |                  0 | baixa       |       556     | janeiro              |           1     | 87,979 (n=1, conf=baixa, sem sinal)  | 77,963 – 98,545      |          0.535 |
| Ilhota                  | casa 4q+              |            1 |                  1 | baixa       |       923.647 | janeiro              |           0.6   | 87,693 (n=1, conf=baixa)             | 77,709 – 98,223      |          0.535 |
| Morretes                | casa 3q               |            1 |                  0 | baixa       |       549     | janeiro              |           1     | 86,872 (n=1, conf=baixa, sem sinal)  | 76,982 – 97,304      |          0.535 |
| Sertãozinho             | casa 3q               |            1 |                  0 | baixa       |       503.263 | janeiro              |           1     | 79,634 (n=1, conf=baixa, sem sinal)  | 70,569 – 89,198      |          0.535 |
| Sertãozinho             | casa 2q               |            1 |                  0 | baixa       |       450     | janeiro              |           1     | 71,206 (n=1, conf=baixa, sem sinal)  | 63,100 – 79,757      |          0.535 |
| Alto São Bento          | casa Studio/1q        |            1 |                  0 | baixa       |       400     | janeiro              |           1     | 63,294 (n=1, conf=baixa, sem sinal)  | 56,089 – 70,895      |          0.535 |
| Sertão do Trombudo      | casa Studio/1q        |            2 |                  0 | baixa       |       390.111 | janeiro              |           1     | 61,730 (n=2, conf=baixa, sem sinal)  | 54,702 – 69,143      |          0.535 |
| Meia Praia              | casa 3q               |            5 |                  1 | baixa       |       625     | janeiro              |           0.6   | 59,338 (n=5, conf=baixa)             | 52,583 – 66,464      |          0.535 |
| Morretes                | casa Studio/1q        |            2 |                  0 | baixa       |       369.107 | janeiro              |           1     | 58,406 (n=2, conf=baixa, sem sinal)  | 51,757 – 65,420      |          0.535 |
| Ilhota                  | casa 3q               |            2 |                  0 | baixa       |       350     | janeiro              |           1     | 55,383 (n=2, conf=baixa, sem sinal)  | 49,078 – 62,033      |          0.535 |
| Ilhota                  | casa 2q               |            2 |                  0 | baixa       |       340.093 | fevereiro_reescalada |           1     | 53,815 (n=2, conf=baixa, sem sinal)  | 47,689 – 60,278      |          0.535 |
| Ilhota                  | apartamento Studio/1q |            2 |                  0 | baixa       |       336     | janeiro              |           1     | 53,167 (n=2, conf=baixa, sem sinal)  | 47,115 – 59,552      |          0.535 |
| Sertãozinho             | casa Studio/1q        |            2 |                  0 | baixa       |       314.32  | janeiro              |           1     | 49,737 (n=2, conf=baixa, sem sinal)  | 44,075 – 55,710      |          0.535 |
| Centro                  | casa Studio/1q        |            1 |                  0 | baixa       |       281.312 | janeiro              |           1     | 44,514 (n=1, conf=baixa, sem sinal)  | 39,446 – 49,859      |          0.535 |
| Canto da Praia          | apartamento 3q        |            1 |                  1 | baixa       |       452.128 | fevereiro_reescalada |           0.6   | 42,926 (n=1, conf=baixa)             | 38,039 – 48,081      |          0.535 |
| Centro                  | casa 2q               |            2 |                  0 | baixa       |       255.319 | fevereiro_reescalada |           1     | 40,401 (n=2, conf=baixa, sem sinal)  | 35,801 – 45,252      |          0.535 |
| Alto São Bento          | apartamento 2q        |            1 |                  0 | baixa       |       251.547 | periodo_dessaz       |           1     | 39,804 (n=1, conf=baixa, sem sinal)  | 35,272 – 44,584      |          0.535 |
| Casa Branca             | casa Studio/1q        |            2 |                  0 | baixa       |       249     | janeiro              |           1     | 39,401 (n=2, conf=baixa, sem sinal)  | 34,915 – 44,132      |          0.535 |
| Várzea                  | casa Studio/1q        |            3 |                  0 | baixa       |       242.692 | janeiro              |           1     | 38,403 (n=3, conf=baixa, sem sinal)  | 34,031 – 43,014      |          0.535 |
| Casa Branca             | apartamento 2q        |           11 |                  2 | baixa       |       343.656 | janeiro              |           0.677 | 36,822 (n=11, conf=baixa)            | 32,630 – 41,244      |          0.535 |
| Leopoldo Zarling        | casa Studio/1q        |            1 |                  0 | baixa       |       207     | janeiro              |           1     | 32,755 (n=1, conf=baixa, sem sinal)  | 29,026 – 36,688      |          0.535 |
| Centro                  | outros Studio/1q      |            3 |                  0 | baixa       |       200     | janeiro              |           1     | 31,647 (n=3, conf=baixa, sem sinal)  | 28,044 – 35,448      |          0.535 |
| Meia Praia              | outros Studio/1q      |           11 |                  0 | baixa       |       200     | janeiro              |           1     | 31,647 (n=11, conf=baixa, sem sinal) | 28,044 – 35,448      |          0.535 |
| Meia Praia              | casa Studio/1q        |            1 |                  0 | baixa       |       195     | janeiro              |           1     | 30,856 (n=1, conf=baixa, sem sinal)  | 27,343 – 34,561      |          0.535 |
| Jardim Praia Mar        | casa Studio/1q        |            1 |                  0 | baixa       |       184     | janeiro              |           1     | 29,115 (n=1, conf=baixa, sem sinal)  | 25,801 – 32,612      |          0.535 |
| Alto São Bento          | apartamento Studio/1q |            2 |                  0 | baixa       |       170     | janeiro              |           1     | 26,900 (n=2, conf=baixa, sem sinal)  | 23,838 – 30,131      |          0.535 |
| Morretes                | outros Studio/1q      |            1 |                  0 | baixa       |       124.715 | fevereiro_reescalada |           1     | 19,734 (n=1, conf=baixa, sem sinal)  | 17,488 – 22,104      |          0.535 |
| Tabuleiro dos Oliveiras | outros Studio/1q      |            1 |                  0 | baixa       |       100     | janeiro              |           1     | 15,824 (n=1, conf=baixa, sem sinal)  | 14,022 – 17,724      |          0.535 |
| Meia Praia              | outros 2q             |            1 |                  0 | baixa       |        95.745 | fevereiro_reescalada |           1     | 15,150 (n=1, conf=baixa, sem sinal)  | 13,426 – 16,970      |          0.535 |

## Marginal por perfil (cenario base)

| perfil                |   n_listings |   n_com_inferencia | confianca   |   diaria_base |   fator_demanda |   receita_anual_conserv |   receita_anual_base |   receita_anual_otim |   share_4meses |
|:----------------------|-------------:|-------------------:|:------------|--------------:|----------------:|------------------------:|---------------------:|---------------------:|---------------:|
| casa 4q+              |           18 |                  9 | baixa       |      1752.41  |           0.6   |                147436   |             166377   |             186357   |          0.535 |
| apartamento 4q+       |           74 |                 36 | alta        |      1455     |           0.6   |                122414   |             138140   |             154729   |          0.535 |
| apartamento 3q        |          390 |                290 | alta        |       850     |           0.944 |                112532   |             126989   |             142239   |          0.535 |
| casa 2q               |           17 |                  7 | baixa       |       621.862 |           1.132 |                 98689.6 |             111368   |             122073   |          0.535 |
| hotel Studio/1q       |            1 |                  0 | baixa       |       700     |           1     |                 98155.4 |             110765   |             124067   |          0.535 |
| apartamento 2q        |          333 |                181 | alta        |       605     |           0.991 |                 84099.5 |              94903.6 |             106300   |          0.535 |
| apartamento Studio/1q |          114 |                 88 | alta        |       500.45  |           1.145 |                 80326.6 |              90646   |              98870.4 |          0.535 |
| casa Studio/1q        |           21 |                  0 | baixa       |       378     |           1     |                 53003.9 |              59813.2 |              66996.1 |          0.535 |
| casa 3q               |           14 |                  1 | baixa       |       625     |           0.6   |                 52583.2 |              59338.5 |              66464.4 |          0.535 |
| outros Studio/1q      |           16 |                  0 | baixa       |       200     |           1     |                 28044.4 |              31647.2 |              35447.7 |          0.535 |
| outros 2q             |            1 |                  0 | baixa       |        95.745 |           1     |                 13425.5 |              15150.3 |              16969.6 |          0.535 |

## Marginal por bairro (cenario base)

| suburb                  |   n_listings |   n_com_inferencia | confianca   |   diaria_base |   fator_demanda |   receita_anual_conserv |   receita_anual_base |   receita_anual_otim |   share_4meses |
|:------------------------|-------------:|-------------------:|:------------|--------------:|----------------:|------------------------:|---------------------:|---------------------:|---------------:|
| Tabuleiro dos Oliveiras |           20 |                  9 | baixa       |       717.867 |           1.215 |                122324   |             137901   |             146773   |          0.534 |
| Canto da Praia          |            9 |                  3 | baixa       |       856.726 |           0.871 |                104587   |             118023   |             132196   |          0.535 |
| Centro                  |          205 |                150 | alta        |       638     |           1.14  |                101977   |             115078   |             125747   |          0.535 |
| Sem bairro              |            3 |                  0 | baixa       |       668.318 |           1     |                 93712.9 |             105752   |             118452   |          0.535 |
| Meia Praia              |          632 |                391 | alta        |       749.5   |           0.885 |                 92959.1 |             104901   |             117499   |          0.535 |
| Morretes                |           83 |                 51 | alta        |       596.917 |           0.955 |                 79901.2 |              90165.9 |             100994   |          0.535 |
| Areal                   |            1 |                  0 | baixa       |       556     |           1     |                 77963.4 |              87979.2 |              98544.6 |          0.535 |
| Sertãozinho             |            6 |                  2 | baixa       |       476.632 |           0.871 |                 58185.8 |              65660.8 |              73545.9 |          0.535 |
| Ilhota                  |           10 |                  1 | baixa       |       584.533 |           0.6   |                 49178.7 |              55496.5 |              62161.1 |          0.535 |
| Casa Branca             |           15 |                  3 | baixa       |       354.812 |           0.929 |                 46202.1 |              52137.6 |              58398.7 |          0.535 |
| Alto São Bento          |            5 |                  0 | baixa       |       285     |           1     |                 39963.3 |              45097.3 |              50512.9 |          0.535 |
| Várzea                  |            5 |                  1 | baixa       |       450     |           0.6   |                 37859.9 |              42723.7 |              47854.4 |          0.535 |
| Sertão do Trombudo      |            3 |                  1 | baixa       |       402.222 |           0.6   |                 33840.2 |              38187.6 |              42773.5 |          0.535 |
| Leopoldo Zarling        |            1 |                  0 | baixa       |       207     |           1     |                 29026   |              32754.9 |              36688.3 |          0.535 |
| Jardim Praia Mar        |            1 |                  0 | baixa       |       184     |           1     |                 25800.8 |              29115.4 |              32611.9 |          0.535 |

## Curva mensal (cenario base) — 4 celulas confiaveis com maior receita anual

**Centro · apartamento 3q**
| mes   |   diaria |   ocupacao |   receita_mensal |
|:------|---------:|-----------:|-----------------:|
| jan   |   917.86 |       0.86 |         24489.7  |
| fev   |   862.79 |       0.86 |         20792.5  |
| mar   |   752.64 |       0.59 |         13806.1  |
| abr   |   633.32 |       0.48 |          9198.45 |
| mai   |   569.07 |       0.48 |          8540.78 |
| jun   |   532.36 |       0.48 |          7732.03 |
| jul   |   605.79 |       0.48 |          9091.8  |
| ago   |   532.36 |       0.48 |          7989.76 |
| set   |   550.71 |       0.48 |          7998.65 |
| out   |   605.79 |       0.48 |          9091.8  |
| nov   |   734.29 |       0.59 |         13034.8  |
| dez   |   917.86 |       0.86 |         24489.7  |

**Meia Praia · apartamento 4q+**
| mes   |   diaria |   ocupacao |   receita_mensal |
|:------|---------:|-----------:|-----------------:|
| jan   |  1584.62 |       0.48 |         23579.1  |
| fev   |  1489.54 |       0.48 |         20019.4  |
| mar   |  1299.38 |       0.33 |         13292.7  |
| abr   |  1093.38 |       0.27 |          8856.42 |
| mai   |   982.46 |       0.27 |          8223.2  |
| jun   |   919.08 |       0.27 |          7444.52 |
| jul   |  1045.85 |       0.27 |          8753.73 |
| ago   |   919.08 |       0.27 |          7692.67 |
| set   |   950.77 |       0.27 |          7701.23 |
| out   |  1045.85 |       0.27 |          8753.73 |
| nov   |  1267.69 |       0.33 |         12550.1  |
| dez   |  1584.62 |       0.48 |         23579.1  |

**Centro · apartamento 2q**
| mes   |   diaria |   ocupacao |   receita_mensal |
|:------|---------:|-----------:|-----------------:|
| jan   |   704.71 |       0.97 |         21190.6  |
| fev   |   662.43 |       0.97 |         17991.5  |
| mar   |   577.86 |       0.67 |         12038.7  |
| abr   |   486.25 |       0.55 |          8020.94 |
| mai   |   436.92 |       0.55 |          7447.46 |
| jun   |   408.73 |       0.55 |          6742.24 |
| jul   |   465.11 |       0.55 |          7927.95 |
| ago   |   408.73 |       0.55 |          6966.98 |
| set   |   422.82 |       0.55 |          6974.73 |
| out   |   465.11 |       0.55 |          7927.95 |
| nov   |   563.77 |       0.67 |         11366.2  |
| dez   |   704.71 |       0.97 |         21190.6  |

**Meia Praia · apartamento 3q**
| mes   |   diaria |   ocupacao |   receita_mensal |
|:------|---------:|-----------:|-----------------:|
| jan   |   845.62 |       0.74 |         19380.3  |
| fev   |   794.88 |       0.74 |         16454.5  |
| mar   |   693.4  |       0.51 |         10925.7  |
| abr   |   583.47 |       0.42 |          7279.35 |
| mai   |   524.28 |       0.42 |          6758.89 |
| jun   |   490.46 |       0.42 |          6118.87 |
| jul   |   558.11 |       0.42 |          7194.95 |
| ago   |   490.46 |       0.42 |          6322.84 |
| set   |   507.37 |       0.42 |          6329.87 |
| out   |   558.11 |       0.42 |          7194.95 |
| nov   |   676.49 |       0.51 |         10315.3  |
| dez   |   845.62 |       0.74 |         19380.3  |

## Cross-checks

- `share_4meses` (dez+jan+fev+mar / anual) nas 8 celulas com n_com_inferencia >= 10: min 0.53 · mediana 0.53 · max 0.53. Benchmark informal (Florianopolis): ~0,70 da receita em ~4 meses. Alerta se fora de ~0,45–0,75.
- Celulas grandes fora da faixa: 0
- Como `fator_demanda` e `INDICE_PRECO` sao iguais entre cenarios, `share_4meses` independe do cenario (so a ocupacao de nivel muda).

## Conferencia manual

- Centro · apartamento 3q · mes jan: diaria = 917.86 x 1.00 = 917.86; ocup = clip(0.80 x 1.076) = 0.861; receita = 917.86 x 0.861 x 31 = **24,490**
- Centro · apartamento 3q · mes jul: diaria = 917.86 x 0.66 = 605.79; ocup = clip(0.45 x 1.076) = 0.484; receita = 605.79 x 0.484 x 31 = **9,092**

## Arquivos gravados
- data/processed/premissas_sazonais.parquet  (12 linhas x 8 colunas)
- data/processed/anualizacao_bairro_perfil.parquet  (65 linhas x 16 colunas)
- data/processed/anualizacao_mensal.parquet  (780 linhas x 7 colunas)
- data/processed/anualizacao_perfil.parquet  (11 linhas x 15 colunas)
- data/processed/anualizacao_bairro.parquet  (15 linhas x 15 colunas)