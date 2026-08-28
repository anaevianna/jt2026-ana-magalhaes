# Relatorio de inconsistencias — Etapa 1a (descoberta)

_Gerado em 2026-08-27 23:36. Leitura crua (texto puro), sem nenhuma modificacao nos dados._

> **Nada foi normalizado, convertido ou removido.** Este relatorio existe para decidir, item a item, o que fazer na Etapa 1b (limpeza).

## Base `details` — 4441 linhas x 35 colunas

### Colunas (fracao de valores que sao numero, cardinalidade)
| coluna                     |   frac_numerica |   cardinalidade |
|:---------------------------|----------------:|----------------:|
| airbnb_listing_id          |               1 |            4441 |
| url                        |               0 |            4441 |
| ad_name                    |               0 |            4209 |
| ad_description             |               0 |            3983 |
| space                      |               0 |            1854 |
| house_rules                |               0 |             587 |
| amenities                  |               0 |            3878 |
| safety_features            |               0 |              67 |
| number_of_bathrooms        |               1 |              15 |
| number_of_bedrooms         |               1 |              13 |
| number_of_beds             |               1 |              23 |
| latitude                   |               1 |               1 |
| longitude                  |               1 |               1 |
| check_in                   |               0 |             108 |
| check_out                  |               0 |              20 |
| number_of_guests           |               1 |              16 |
| number_of_reviews          |               1 |             132 |
| cleaning_fee               |               1 |             139 |
| owner_id                   |               1 |            3057 |
| aquisition_date            |               0 |            2624 |
| star_rating                |               1 |              83 |
| picture_count              |               1 |              97 |
| min_nights                 |               1 |               1 |
| guest_satisfaction_overall |               1 |               6 |
| listing_type               |               0 |               4 |
| can_instant_book           |               0 |               3 |
| is_professional            |               0 |               3 |
| accuracy_rating            |               1 |              76 |
| checkin_rating             |               1 |              65 |
| cleanliness_rating         |               1 |              93 |
| communication_rating       |               1 |              67 |
| location_rating            |               1 |              80 |
| value_rating               |               1 |              90 |
| is_new_listing             |               0 |               3 |
| is_guest_favorite          |               0 |               2 |

### Tokens faltantes por coluna (so colunas com algum faltante)
| coluna           |   '' |   % faltante |   <NA> |
|:-----------------|-----:|-------------:|-------:|
| ad_description   |   54 |          1.2 |        |
| space            | 2527 |         56.9 |        |
| check_in         |      |         10   |    446 |
| check_out        |      |         19   |    842 |
| can_instant_book |      |          8   |    355 |
| is_professional  |  355 |          8   |        |
| is_new_listing   |  874 |         19.7 |        |

### Resumo das colunas numericas
| coluna                     |    n |   vazios |   nao_num |   min |   p1 |   p25 |   mediana |   p75 |   p99 |   max |   zeros |   negativos |
|:---------------------------|-----:|---------:|----------:|------:|-----:|------:|----------:|------:|------:|------:|--------:|------------:|
| number_of_reviews          | 4441 |        0 |         0 |     0 |    0 |     0 |      2    |     8 |   106 |   504 |    1540 |           0 |
| cleaning_fee               | 4441 |        0 |         0 |     0 |    0 |   100 |    250    |   300 |   550 |  1200 |     939 |           0 |
| star_rating                | 4441 |        0 |         0 |     0 |    0 |     0 |      4.82 |     5 |     5 |     5 |    1540 |           0 |
| picture_count              | 4441 |        0 |         0 |     0 |    0 |     0 |     12    |    22 |    66 |   195 |    1729 |           0 |
| guest_satisfaction_overall | 4441 |        0 |         0 |     0 |    0 |     0 |      4    |     5 |     5 |     5 |    1540 |           0 |
| accuracy_rating            | 4441 |        0 |         0 |     0 |    0 |     0 |      4.83 |     5 |     5 |     5 |    1540 |           0 |
| checkin_rating             | 4441 |        0 |         0 |     0 |    0 |     0 |      4.93 |     5 |     5 |     5 |    1540 |           0 |
| cleanliness_rating         | 4441 |        0 |         0 |     0 |    0 |     0 |      4.77 |     5 |     5 |     5 |    1540 |           0 |
| communication_rating       | 4441 |        0 |         0 |     0 |    0 |     0 |      4.94 |     5 |     5 |     5 |    1540 |           0 |
| location_rating            | 4441 |        0 |         0 |     0 |    0 |     0 |      4.86 |     5 |     5 |     5 |    1540 |           0 |
| value_rating               | 4441 |        0 |         0 |     0 |    0 |     0 |      4.72 |     5 |     5 |     5 |    1540 |           0 |

### Valores categoricos

**`number_of_bathrooms`** — 15 valores distintos
|   valor |    n |
|--------:|-----:|
|       2 | 2124 |
|       1 | 1003 |
|       3 |  866 |
|       4 |  291 |
|       0 |   65 |
|       5 |   63 |
|       6 |   18 |
|       9 |    3 |
|       7 |    2 |
|      14 |    1 |
|       8 |    1 |
|      16 |    1 |
|      19 |    1 |
|      10 |    1 |
|      13 |    1 |

**`number_of_bedrooms`** — 13 valores distintos
|   valor |    n |
|--------:|-----:|
|       3 | 1922 |
|       2 | 1482 |
|       1 |  549 |
|       4 |  371 |
|       0 |   56 |
|       5 |   41 |
|       6 |    6 |
|       7 |    5 |
|      12 |    4 |
|      10 |    2 |
|      16 |    1 |
|       8 |    1 |
|      11 |    1 |

**`number_of_beds`** — 23 valores distintos
|   valor |    n |
|--------:|-----:|
|       3 | 1391 |
|       4 |  870 |
|       2 |  827 |
|       5 |  452 |
|       1 |  393 |
|       6 |  227 |
|       7 |   97 |
|       0 |   64 |
|       8 |   63 |
|       9 |   17 |
|      10 |   14 |
|      11 |    7 |
|      12 |    6 |
|      15 |    3 |
|      14 |    2 |
|      30 |    1 |
|      44 |    1 |
|      16 |    1 |
|      50 |    1 |
|      25 |    1 |
|      34 |    1 |
|      23 |    1 |
|      40 |    1 |

**`check_in`** — 108 valores distintos
| valor                   |   n |
|:------------------------|----:|
| Check-in após 15:00     | 898 |
| Check-in após 14:00     | 884 |
| <NA>                    | 446 |
| Check-in flexível       | 215 |
| Check-in: 15:00 - 20:00 | 205 |
| Check-in após 13:00     | 155 |
| Check-in: 14:00 - 22:00 | 146 |
| Check-in: 14:00 - 18:00 | 132 |
| Check-in após 12:00     | 121 |
| Check-in: 14:00 - 20:00 | 119 |
| Check-in: 15:00 - 22:00 |  88 |
| Check-in: 15:00 - 18:00 |  71 |
| Check-in após 16:00     |  64 |
| Check-in: 14:00 - 23:00 |  52 |
| Check-in: 14:00 - 21:00 |  52 |
| Check-in: 15:00 - 21:00 |  48 |
| Check-in: 15:00 - 23:00 |  48 |
| Check-in: 14:00 - 19:00 |  47 |
| Check-in: 14:00 - 00:00 |  45 |
| Check-in: 14:00 - 16:00 |  43 |
| Check-in: 15:00 - 17:00 |  33 |
| Check-in: 15:00 - 19:00 |  32 |
| Check-in após 10:00     |  28 |
| Check-in: 12:00 - 14:00 |  28 |
| Check-in: 15:00 - 00:00 |  27 |
| Check-in: 13:00 - 20:00 |  21 |
| Check-in: 16:00 - 22:00 |  16 |
| Check-in após 11:00     |  16 |
| Check-in após 08:00     |  15 |
| Check-in: 16:00 - 20:00 |  15 |
| Check-in: 10:00 - 12:00 |  15 |
| Check-in: 13:00 - 15:00 |  14 |
| Check-in: 14:00 - 17:00 |  13 |
| Check-in após 09:00     |  12 |
| Check-in: 12:00 - 18:00 |  12 |
| Check-in: 14:00 - 02:00 |  12 |
| Check-in: 12:00 - 20:00 |  11 |
| Check-in: 13:00 - 22:00 |  10 |
| Check-in: 13:00 - 21:00 |   8 |
| Check-in após 18:00     |   8 |
_... 68 valores adicionais nao listados._

**`check_out`** — 20 valores distintos
| valor                    |    n |
|:-------------------------|-----:|
| Checkout antes das 10:00 | 1493 |
| <NA>                     |  842 |
| Checkout antes das 11:00 |  815 |
| Checkout antes das 12:00 |  524 |
| Checkout antes das 09:00 |  512 |
| Checkout antes das 14:00 |   77 |
| Checkout antes das 13:00 |   51 |
| Checkout antes das 08:00 |   46 |
| Checkout antes das 15:00 |   26 |
| Checkout antes das 16:00 |   16 |
| Checkout antes das 18:00 |   11 |
| Checkout antes das 17:00 |    7 |
| Checkout antes das 00:00 |    6 |
| Checkout antes das 07:00 |    5 |
| Checkout antes das 20:00 |    4 |
| Checkout antes das 22:00 |    2 |
| Checkout antes das 21:00 |    1 |
| Checkout antes das 19:00 |    1 |
| Checkout antes das 01:00 |    1 |
| Checkout antes das 23:00 |    1 |

**`number_of_guests`** — 16 valores distintos
|   valor |    n |
|--------:|-----:|
|       6 | 1224 |
|       8 |  997 |
|       4 |  493 |
|       5 |  371 |
|      10 |  327 |
|       7 |  317 |
|       2 |  251 |
|       9 |  152 |
|      12 |   98 |
|       3 |   88 |
|      16 |   37 |
|      11 |   33 |
|      15 |   18 |
|       1 |   14 |
|      14 |   13 |
|      13 |    8 |

**`min_nights`** — 1 valores distintos
|   valor |    n |
|--------:|-----:|
|       0 | 4441 |

**`listing_type`** — 4 valores distintos
| valor       |    n |
|:------------|-----:|
| apartamento | 3710 |
| casa        |  443 |
| outros      |  245 |
| hotel       |   43 |

**`can_instant_book`** — 3 valores distintos
| valor   |    n |
|:--------|-----:|
| false   | 3127 |
| true    |  959 |
| <NA>    |  355 |

**`is_professional`** — 3 valores distintos
| valor      |    n |
|:-----------|-----:|
| false      | 3697 |
| true       |  389 |
| '' (vazio) |  355 |

**`is_new_listing`** — 3 valores distintos
| valor      |    n |
|:-----------|-----:|
| false      | 2836 |
| '' (vazio) |  874 |
| true       |  731 |

**`is_guest_favorite`** — 2 valores distintos
| valor   |    n |
|:--------|-----:|
| false   | 3567 |
| true    |  874 |

### Colunas de texto livre / identificadores (cardinalidade + exemplos)
| coluna            |   distintos |   vazios | exemplos                                                                                                |
|:------------------|------------:|---------:|:--------------------------------------------------------------------------------------------------------|
| airbnb_listing_id |        4441 |        0 | 1018938592594574382 | 991407580891691701                                                                |
| url               |        4441 |        0 | https://www.airbnb.com.br/rooms/101893859259457438 | https://www.airbnb.com.br/rooms/991407580891691701 |
| ad_name           |        4209 |        0 | Apartamento em centro itapema | Apto em otima localização em Meia Praia EIO6031                         |
| ad_description    |        3983 |       54 | Aconchegante, bem iluminado, poucos metros do mar, | Este espaçoso apto é perfeito para família ou grup |
| space             |        1854 |     2527 | <br />Para o conforto de nossos hóspedes, o imóvel | <br />O hóspede pode usar todas as áreas do condom |
| house_rules       |         587 |        0 | ["Máximo de 4 hóspedes", "Não é permitido animais  | ["Máximo de 6 hóspedes", "Não é permitido animais  |
| amenities         |        3878 |        0 | ["Chuveiro externo", "Máquina de lavar Gratuito",  | ["Secador de cabelo", "Água quente", "Máquina de L |
| safety_features   |          67 |        0 | ["Alarme de monóxido de carbono não informado", "D | ["Não há alarme de monóxido de carbono", "Não há a |
| latitude          |           1 |        0 | 0.0 | 0.0                                                                                               |
| longitude         |           1 |        0 | 0.0 | 0.0                                                                                               |
| owner_id          |        3057 |        0 | 545255849 | 227777128                                                                                   |
| aquisition_date   |        2624 |        0 | 2025-01-13 02:58:38.000 | 2025-01-13 02:58:40.000                                                       |

### Duplicatas
- Linhas inteiras duplicadas: **0**
- Duplicadas pela chave `airbnb_listing_id`: **0**

## Base `mesh` — 4441 linhas x 8 colunas

### Colunas (fracao de valores que sao numero, cardinalidade)
| coluna            |   frac_numerica |   cardinalidade |
|:------------------|----------------:|----------------:|
| airbnb_listing_id |               1 |            4441 |
| latitude          |               1 |            3349 |
| longitude         |               1 |            3143 |
| suburb            |               0 |              16 |
| country           |               0 |               1 |
| state             |               0 |               1 |
| city              |               0 |               1 |
| aquisition_date   |               0 |            2362 |

### Tokens faltantes por coluna (so colunas com algum faltante)
| coluna   |   none |   % faltante |
|:---------|-------:|-------------:|
| suburb   |      5 |          0.1 |

### Valores categoricos

**`suburb`** — 16 valores distintos
| valor                   |    n |
|:------------------------|-----:|
| Meia Praia              | 2860 |
| Centro                  |  657 |
| Morretes                |  441 |
| Tabuleiro dos Oliveiras |  129 |
| Casa Branca             |   88 |
| Alto Sao Bento          |   62 |
| Ilhota                  |   56 |
| Varzea                  |   43 |
| Canto da Praia          |   28 |
| Sertao do Trombudo      |   22 |
| Sertaozinho             |   21 |
| Leopoldo Zarling        |   18 |
| Areal                   |    5 |
| Jardim Praiamar         |    5 |
| none                    |    5 |
| Lameiro                 |    1 |

**`country`** — 1 valores distintos
| valor   |    n |
|:--------|-----:|
| Brasil  | 4441 |

**`state`** — 1 valores distintos
| valor          |    n |
|:---------------|-----:|
| Santa Catarina | 4441 |

**`city`** — 1 valores distintos
| valor   |    n |
|:--------|-----:|
| Itapema | 4441 |

### Colunas de texto livre / identificadores (cardinalidade + exemplos)
| coluna            |   distintos |   vazios | exemplos                                          |
|:------------------|------------:|---------:|:--------------------------------------------------|
| airbnb_listing_id |        4441 |        0 | 1207992119242235910 | 794092172388379022          |
| latitude          |        3349 |        0 | -27.09306 | -27.0940494537                        |
| longitude         |        3143 |        0 | -48.61326 | -48.6120910645                        |
| aquisition_date   |        2362 |        0 | 2025-11-03 19:00:38.406 | 2023-06-26 19:14:29.000 |

### Duplicatas
- Linhas inteiras duplicadas: **0**
- Duplicadas pela chave `airbnb_listing_id`: **0**

## Base `hosts` — 4440 linhas x 11 colunas

### Colunas (fracao de valores que sao numero, cardinalidade)
| coluna                 |   frac_numerica |   cardinalidade |
|:-----------------------|----------------:|----------------:|
| owner_id               |               1 |            3057 |
| owner                  |               0 |            1726 |
| is_superhost           |               0 |               2 |
| number_of_reviews_host |               1 |             223 |
| is_verified            |               0 |               2 |
| star_rating_host       |               1 |              93 |
| years_host             |               1 |              14 |
| months_host            |               1 |              12 |
| response_rate_shown    |               0 |               1 |
| response_time_shown    |               0 |               1 |
| host_snapshot_date     |               0 |            2624 |

### Tokens faltantes por coluna (so colunas com algum faltante)
| coluna              |   <NA> |   % faltante |
|:--------------------|-------:|-------------:|
| response_rate_shown |   4440 |          100 |
| response_time_shown |   4440 |          100 |

### Resumo das colunas numericas
| coluna                 |    n |   vazios |   nao_num |   min |   p1 |   p25 |   mediana |   p75 |   p99 |   max |   zeros |   negativos |
|:-----------------------|-----:|---------:|----------:|------:|-----:|------:|----------:|------:|------:|------:|--------:|------------:|
| number_of_reviews_host | 4440 |        0 |         0 |     0 |    0 |  1    |      7    |    34 | 41299 | 41299 |     854 |           0 |
| star_rating_host       | 4440 |        0 |         0 |     0 |    0 |  4.47 |      4.86 |     5 |     5 |     5 |     854 |           0 |

### Valores categoricos

**`is_superhost`** — 2 valores distintos
| valor   |    n |
|:--------|-----:|
| false   | 3549 |
| true    |  891 |

**`is_verified`** — 2 valores distintos
| valor   |    n |
|:--------|-----:|
| true    | 4411 |
| false   |   29 |

**`years_host`** — 14 valores distintos
|   valor |   n |
|--------:|----:|
|       0 | 921 |
|       1 | 709 |
|       5 | 523 |
|       6 | 511 |
|       2 | 486 |
|       3 | 355 |
|       7 | 289 |
|       4 | 281 |
|       8 | 229 |
|       9 |  93 |
|      10 |  32 |
|      11 |   5 |
|      12 |   4 |
|      13 |   2 |

**`months_host`** — 12 valores distintos
|   valor |   n |
|--------:|----:|
|       0 | 917 |
|       1 | 871 |
|       2 | 643 |
|      11 | 436 |
|       3 | 413 |
|       4 | 247 |
|       5 | 242 |
|      10 | 202 |
|       7 | 158 |
|       6 | 122 |
|       9 | 116 |
|       8 |  73 |

**`response_rate_shown`** — 1 valores distintos
| valor   |    n |
|:--------|-----:|
| <NA>    | 4440 |

**`response_time_shown`** — 1 valores distintos
| valor   |    n |
|:--------|-----:|
| <NA>    | 4440 |

### Colunas de texto livre / identificadores (cardinalidade + exemplos)
| coluna             |   distintos |   vazios | exemplos                                          |
|:-------------------|------------:|---------:|:--------------------------------------------------|
| owner_id           |        3057 |        0 | 167418369 | 433162432                             |
| owner              |        1726 |        0 | Cristiane | Adriana                               |
| host_snapshot_date |        2624 |        0 | 2025-01-13 02:25:40.000 | 2025-01-13 02:25:41.000 |

### Duplicatas
- Linhas inteiras duplicadas: **0**
- Duplicadas pela chave `owner_id`: **1383**

## Base `price` — 118839 linhas x 4 colunas

### Colunas (fracao de valores que sao numero, cardinalidade)
| coluna            |   frac_numerica |   cardinalidade |
|:------------------|----------------:|----------------:|
| airbnb_listing_id |               1 |            1005 |
| date              |               0 |             105 |
| price             |               1 |            4396 |
| aquisition_date   |               0 |            4172 |

### Tokens faltantes por coluna (so colunas com algum faltante)
_(nada a reportar)_

### Resumo das colunas numericas
| coluna   |      n |   vazios |   nao_num |   min |     p1 |   p25 |   mediana |   p75 |   p99 |   max |   zeros |   negativos |
|:---------|-------:|---------:|----------:|------:|-------:|------:|----------:|------:|------:|------:|--------:|------------:|
| price    | 118839 |        0 |         0 |    63 | 192.38 |   450 |       607 |   842 |  2250 | 29000 |       0 |           0 |

### Valores categoricos

**`date`** — 105 valores distintos
| valor      |    n |
|:-----------|-----:|
| 2025-03-31 | 2029 |
| 2025-03-30 | 2006 |
| 2025-03-29 | 1961 |
| 2025-03-28 | 1948 |
| 2025-03-26 | 1935 |
| 2025-03-27 | 1933 |
| 2025-03-25 | 1910 |
| 2025-03-24 | 1890 |
| 2025-04-04 | 1877 |
| 2025-04-02 | 1876 |
| 2025-04-01 | 1872 |
| 2025-04-05 | 1869 |
| 2025-04-03 | 1860 |
| 2025-03-23 | 1845 |
| 2025-04-06 | 1820 |
| 2025-03-22 | 1791 |
| 2025-03-21 | 1757 |
| 2025-03-20 | 1747 |
| 2025-03-19 | 1745 |
| 2025-03-18 | 1731 |
| 2025-02-26 | 1731 |
| 2025-03-06 | 1723 |
| 2025-02-27 | 1719 |
| 2025-03-17 | 1709 |
| 2025-03-07 | 1699 |
| 2025-03-05 | 1695 |
| 2025-03-10 | 1687 |
| 2025-03-08 | 1677 |
| 2025-03-09 | 1673 |
| 2025-02-25 | 1673 |
| 2025-03-12 | 1665 |
| 2025-03-16 | 1665 |
| 2025-03-11 | 1662 |
| 2025-03-13 | 1653 |
| 2025-03-14 | 1640 |
| 2025-03-15 | 1639 |
| 2025-02-24 | 1588 |
| 2025-02-28 | 1582 |
| 2025-03-04 | 1553 |
| 2025-02-23 | 1498 |
_... 65 valores adicionais nao listados._

### Colunas de texto livre / identificadores (cardinalidade + exemplos)
| coluna            |   distintos |   vazios | exemplos                                          |
|:------------------|------------:|---------:|:--------------------------------------------------|
| airbnb_listing_id |        1005 |        0 | 1002785860497857801 | 1002785860497857801         |
| aquisition_date   |        4172 |        0 | 2025-01-07 13:25:06.000 | 2025-01-07 13:25:06.000 |

### Duplicatas
- Linhas inteiras duplicadas: **0**
- Duplicadas pela chave `airbnb_listing_id + date + aquisition_date`: **0**

## Base `vivareal` — 8329 linhas x 22 colunas

### Colunas (fracao de valores que sao numero, cardinalidade)
| coluna            |   frac_numerica |   cardinalidade |
|:------------------|----------------:|----------------:|
| listing_id        |               1 |            8293 |
| link_url          |               0 |            8293 |
| listing_title     |               0 |            5874 |
| business_types    |               0 |               2 |
| listing_type      |               0 |               5 |
| property_type     |               0 |               1 |
| sale_price        |               1 |            2748 |
| rental_price      |               1 |               2 |
| rental_period     |               0 |               2 |
| yearly_iptu       |               1 |             508 |
| monthly_condo_fee |               1 |             410 |
| amenities         |               0 |            5037 |
| usable_area       |               1 |             445 |
| bathrooms         |               1 |              13 |
| bedrooms          |               1 |              10 |
| parking_spaces    |               1 |              14 |
| state             |               0 |               2 |
| city              |               0 |               1 |
| suburb            |               0 |              26 |
| advertiser_name   |               0 |             471 |
| portal            |               0 |               1 |
| aquisition_date   |               0 |               1 |

### Tokens faltantes por coluna (so colunas com algum faltante)
| coluna            |   '' |   % faltante |   <NA> |
|:------------------|-----:|-------------:|-------:|
| rental_price      | 8327 |        100   |        |
| rental_period     |      |        100   |   8327 |
| yearly_iptu       | 2714 |         32.6 |        |
| monthly_condo_fee | 2490 |         29.9 |        |
| state             |    2 |          0   |        |
| suburb            |   98 |          1.2 |        |

### Resumo das colunas numericas
| coluna            |    n |   vazios |   nao_num |   min |        p1 |    p25 |      mediana |          p75 |             p99 |           max |   zeros |   negativos |
|:------------------|-----:|---------:|----------:|------:|----------:|-------:|-------------:|-------------:|----------------:|--------------:|--------:|------------:|
| sale_price        | 8329 |        0 |         0 | 10000 | 450000    | 900000 |     1.75e+06 |     2.89e+06 |     1.29907e+07 |      4.4e+07  |       0 |           0 |
| rental_price      |    2 |     8327 |         0 | 15000 |  15000    |  15000 | 15000        | 15000        | 15000           |  15000        |       0 |           0 |
| yearly_iptu       | 5615 |     2714 |         0 |     0 |      0    |      0 |   150        |  1200        | 10753.1         |      2.8e+06  |    2231 |           0 |
| monthly_condo_fee | 5839 |     2490 |         0 |     0 |      0    |      0 |   290        |   616        |  2462           |      3.15e+06 |    2364 |           0 |
| usable_area       | 8329 |        0 |         0 |     0 |     38.56 |     85 |   128        |   180        |   811           | 188000        |      11 |           0 |

### Valores categoricos

**`business_types`** — 2 valores distintos
| valor   |    n |
|:--------|-----:|
| Venda   | 8327 |
| Ambos   |    2 |

**`listing_type`** — 5 valores distintos
| valor       |    n |
|:------------|-----:|
| apartamento | 7529 |
| casa        |  547 |
| terreno     |  164 |
| comercial   |   79 |
| outros      |   10 |

**`property_type`** — 1 valores distintos
| valor   |    n |
|:--------|-----:|
| UNIT    | 8329 |

**`rental_period`** — 2 valores distintos
| valor   |    n |
|:--------|-----:|
| <NA>    | 8327 |
| MONTHLY |    2 |

**`bathrooms`** — 13 valores distintos
|   valor |    n |
|--------:|-----:|
|       4 | 2253 |
|       3 | 1668 |
|       2 | 1641 |
|       5 | 1439 |
|       1 |  967 |
|       0 |  172 |
|       6 |  139 |
|       7 |   34 |
|       8 |    8 |
|       9 |    3 |
|      10 |    3 |
|      11 |    1 |
|      17 |    1 |

**`bedrooms`** — 10 valores distintos
|   valor |    n |
|--------:|-----:|
|       3 | 3435 |
|       4 | 2240 |
|       2 | 2076 |
|       0 |  230 |
|       1 |  179 |
|       5 |  136 |
|       6 |   24 |
|       7 |    7 |
|      11 |    1 |
|       8 |    1 |

**`parking_spaces`** — 14 valores distintos
|   valor |    n |
|--------:|-----:|
|       2 | 3012 |
|       3 | 2294 |
|       1 | 2240 |
|       4 |  374 |
|       0 |  309 |
|       5 |   49 |
|       6 |   28 |
|       8 |    9 |
|       7 |    6 |
|      20 |    2 |
|      10 |    2 |
|      29 |    2 |
|      30 |    1 |
|      13 |    1 |

**`state`** — 2 valores distintos
| valor      |    n |
|:-----------|-----:|
| SC         | 8327 |
| '' (vazio) |    2 |

**`city`** — 1 valores distintos
| valor   |    n |
|:--------|-----:|
| Itapema | 8329 |

**`suburb`** — 26 valores distintos
| valor                   |    n |
|:------------------------|-----:|
| Meia Praia              | 3452 |
| Morretes                | 1777 |
| Centro                  | 1009 |
| Andorinha               |  782 |
| Castelo Branco          |  510 |
| Canto da Praia          |  131 |
| Tabuleiro dos Oliveiras |  128 |
| Jardim Praia Mar        |  104 |
| '' (vazio)              |   98 |
| Casa Branca             |   95 |
| Alto São Bento          |   66 |
| Ilhota                  |   55 |
| Varzea                  |   47 |
| Sertão do Trombudo      |   40 |
| Meia praia              |    8 |
| Tabuleiro               |    6 |
| meia praia              |    6 |
| Estreito                |    5 |
| Itapema                 |    2 |
| Sertão Do Trombudo      |    2 |
| Sertãozinho             |    1 |
| Ocean Tower             |    1 |
| MEIA PRAIA              |    1 |
| Meia Praia - Frente Mar |    1 |
| Taboleiro               |    1 |
| CENTRO                  |    1 |

**`portal`** — 1 valores distintos
| valor    |    n |
|:---------|-----:|
| GRUPOZAP | 8329 |

### Colunas de texto livre / identificadores (cardinalidade + exemplos)
| coluna          |   distintos |   vazios | exemplos                                                                                                |
|:----------------|------------:|---------:|:--------------------------------------------------------------------------------------------------------|
| listing_id      |        8293 |        0 | 2687011752 | 2697432835                                                                                 |
| link_url        |        8293 |        0 | https://www.vivareal.com.br/imovel/apartamento-3-q | https://www.vivareal.com.br/imovel/apartamento-3-q |
| listing_title   |        5874 |        0 | ITAPEMA - Apartamento Padrão - Meia Praia | Apartamento com 118 m² 3 suítes em Itapema - SC -           |
| amenities       |        5037 |        0 | ["POOL", "ELEVATOR", "PLAYGROUND", "PARTY_HALL"] | []                                                   |
| advertiser_name |         471 |        0 | Leonardo Batista | JMARINHO IMÓVEIS                                                                     |
| aquisition_date |           1 |        0 | 2025-01-11 00:00:00.000 | 2025-01-11 00:00:00.000                                                       |

### Duplicatas
- Linhas inteiras duplicadas: **35**
- Duplicadas pela chave `listing_id`: **36**

## Especifico — `price` (Price_AV)

### Capturas (pela DATA de `aquisition_date`)
| dia_captura   |     n |
|:--------------|------:|
| 2025-01-20    | 42023 |
| 2025-01-07    | 38991 |
| 2025-01-06    | 37825 |

### Nº de dias de captura por listing
|   dias_de_captura |   n_listings |
|------------------:|-------------:|
|                 1 |          332 |
|                 2 |           45 |
|                 3 |          628 |
- Listings distintos em Price: **1005**

### Datas de estadia (`date`)
- Min: 2025-01-06 00:00:00  |  Max: 2025-04-20 00:00:00  |  Nao parseaveis: 0
| mes_estadia   |     n |
|:--------------|------:|
| 2025-01       | 10057 |
| 2025-02       | 34864 |
| 2025-03       | 53828 |
| 2025-04       | 20090 |

### Preco
- Nulos/nao numericos: 0  |  zeros: 0  |  negativos: 0
- min 63.00 | mediana 607.00 | p99 2250.00 | max 29000.00

## Especifico — `details` (Details)

### Distribuicao de `number_of_bedrooms` (base para as faixas de perfil)
|   quartos |    n |
|----------:|-----:|
|         0 |   56 |
|         1 |  549 |
|        10 |    2 |
|        11 |    1 |
|        12 |    4 |
|        16 |    1 |
|         2 | 1482 |
|         3 | 1922 |
|         4 |  371 |
|         5 |   41 |
|         6 |    6 |
|         7 |    5 |
|         8 |    1 |

### Listings sem avaliacao
- Com TODOS os ratings = 0: **1540** de 4441
- Com `number_of_reviews` = 0: **1540**
- `star_rating` = 0: **1540**

### `listing_type` x faixa de quartos (previa do campo `perfil`)
| listing_type   |   Studio/0q |   1q |   2q |   3q |   4q+ |
|:---------------|------------:|-----:|-----:|-----:|------:|
| apartamento    |          38 |  233 | 1312 | 1759 |   368 |
| casa           |          10 |   90 |  135 |  147 |    61 |
| hotel          |           0 |   21 |   14 |    7 |     1 |
| outros         |           8 |  205 |   21 |    9 |     2 |

## Especifico — `vivareal` (VivaReal)

| business_types   |    n |
|:-----------------|-----:|
| Venda            | 8327 |
| Ambos            |    2 |

| property_type   |    n |
|:----------------|-----:|
| UNIT            | 8329 |

| listing_type   |    n |
|:---------------|-----:|
| apartamento    | 7529 |
| casa           |  547 |
| terreno        |  164 |
| comercial      |   79 |
| outros         |   10 |

| rental_period   |    n |
|:----------------|-----:|
| <NA>            | 8327 |
| MONTHLY         |    2 |

| portal   |    n |
|:---------|-----:|
| GRUPOZAP | 8329 |

### `sale_price`
- Vazio/nao numerico: 0 | zero: 0
- min 10000 | p25 900000 | mediana 1750000 | p75 2890000 | p99 12990736 | max 44000000

- `monthly_condo_fee` preenchido em **5839** de 8329 linhas
- `yearly_iptu` preenchido em **5615** de 8329 linhas

### `bathrooms` vs `bedrooms`
- Linhas com `bathrooms` > `bedrooms`: **4059**
- Linhas com `bathrooms` >= 2x `bedrooms`: **273**
|   quartos \ banheiros |   0 |   1 |    2 |   3 |    4 |    5 |   6 |   7 |   8 |   9 |   10 |   11 |   17 |
|----------------------:|----:|----:|-----:|----:|-----:|-----:|----:|----:|----:|----:|-----:|-----:|-----:|
|                     0 | 168 |  54 |    5 |   0 |    0 |    3 |   0 |   0 |   0 |   0 |    0 |    0 |    0 |
|                     1 |   4 | 144 |   26 |   2 |    3 |    0 |   0 |   0 |   0 |   0 |    0 |    0 |    0 |
|                     2 |   0 | 380 | 1043 | 647 |    3 |    3 |   0 |   0 |   0 |   0 |    0 |    0 |    0 |
|                     3 |   0 | 254 |  528 | 889 | 1734 |   28 |   0 |   2 |   0 |   0 |    0 |    0 |    0 |
|                     4 |   0 | 132 |   36 | 124 |  505 | 1368 |  70 |   1 |   0 |   2 |    1 |    0 |    1 |
|                     5 |   0 |   2 |    2 |   5 |    6 |   32 |  66 |  20 |   3 |   0 |    0 |    0 |    0 |
|                     6 |   0 |   1 |    1 |   1 |    2 |    5 |   2 |  10 |   2 |   0 |    0 |    0 |    0 |
|                     7 |   0 |   0 |    0 |   0 |    0 |    0 |   1 |   1 |   2 |   1 |    2 |    0 |    0 |
|                     8 |   0 |   0 |    0 |   0 |    0 |    0 |   0 |   0 |   1 |   0 |    0 |    0 |    0 |
|                    11 |   0 |   0 |    0 |   0 |    0 |    0 |   0 |   0 |   0 |   0 |    0 |    1 |    0 |

### `usable_area`
- min 0 | p1 39 | mediana 128 | p99 811 | max 188000
- Area <= 10 m2: 66 | Area > 1000 m2: 68

- Duplicatas por `link_url`: **36**

## Cruzamentos entre bases

### `suburb`: Mesh vs VivaReal (agrupado por grafia normalizada)
| normalizado             | grafias Mesh                    | grafias VivaReal                                                          | so em uma base   |
|:------------------------|:--------------------------------|:--------------------------------------------------------------------------|:-----------------|
|                         | —                               | '' (98)                                                                   | SIM              |
| alto sao bento          | 'Alto Sao Bento' (62)           | 'Alto São Bento' (66)                                                     |                  |
| andorinha               | —                               | 'Andorinha' (782)                                                         | SIM              |
| areal                   | 'Areal' (5)                     | —                                                                         | SIM              |
| canto da praia          | 'Canto da Praia' (28)           | 'Canto da Praia' (131)                                                    |                  |
| casa branca             | 'Casa Branca' (88)              | 'Casa Branca' (95)                                                        |                  |
| castelo branco          | —                               | 'Castelo Branco' (510)                                                    | SIM              |
| centro                  | 'Centro' (657)                  | 'Centro' (1009), 'CENTRO' (1)                                             |                  |
| estreito                | —                               | 'Estreito' (5)                                                            | SIM              |
| ilhota                  | 'Ilhota' (56)                   | 'Ilhota' (55)                                                             |                  |
| itapema                 | —                               | 'Itapema' (2)                                                             | SIM              |
| jardim praia mar        | —                               | 'Jardim Praia Mar' (104)                                                  | SIM              |
| jardim praiamar         | 'Jardim Praiamar' (5)           | —                                                                         | SIM              |
| lameiro                 | 'Lameiro' (1)                   | —                                                                         | SIM              |
| leopoldo zarling        | 'Leopoldo Zarling' (18)         | —                                                                         | SIM              |
| meia praia              | 'Meia Praia' (2860)             | 'Meia Praia' (3452), 'Meia praia' (8), 'meia praia' (6), 'MEIA PRAIA' (1) |                  |
| meia praia - frente mar | —                               | 'Meia Praia - Frente Mar' (1)                                             | SIM              |
| morretes                | 'Morretes' (441)                | 'Morretes' (1777)                                                         |                  |
| none                    | 'none' (5)                      | —                                                                         | SIM              |
| ocean tower             | —                               | 'Ocean Tower' (1)                                                         | SIM              |
| sertao do trombudo      | 'Sertao do Trombudo' (22)       | 'Sertão do Trombudo' (40), 'Sertão Do Trombudo' (2)                       |                  |
| sertaozinho             | 'Sertaozinho' (21)              | 'Sertãozinho' (1)                                                         |                  |
| taboleiro               | —                               | 'Taboleiro' (1)                                                           | SIM              |
| tabuleiro               | —                               | 'Tabuleiro' (6)                                                           | SIM              |
| tabuleiro dos oliveiras | 'Tabuleiro dos Oliveiras' (129) | 'Tabuleiro dos Oliveiras' (128)                                           |                  |
| varzea                  | 'Varzea' (43)                   | 'Varzea' (47)                                                             |                  |

### Chaves `airbnb_listing_id`
- Em Details mas nao em Mesh: **0**
- Em Mesh mas nao em Details: **0**
- Em Price mas nao em Details: **6**
- Listings 'ativos' (Details presentes em Price): **999** de 4441 (22.5%)

### Chaves `owner_id`
- Em Details mas nao em Hosts: **0**
- Em Hosts mas nao em Details: **0**
