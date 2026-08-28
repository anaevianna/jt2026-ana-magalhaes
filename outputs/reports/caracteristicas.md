# Relatorio de caracteristicas — Etapa 5

_Gerado em 2026-08-27 23:36. Fonte: metricas_listing_mes (Etapa 2) + details/hosts (Etapa 1b). Saida: data/processed/{performance_listing,caracteristicas_*}._

> ## AVISO IMPORTANTE — a ocupacao inferida (Etapa 2) e APENAS REFERENCIA
> 
> `proxy_receita_jf` usa `dias_reservados` de jan+fev, que so capta reservas feitas entre 06 e 20/jan/2025. E um sinal **relativo** de demanda, nao a receita real. Serve para ordenar listings entre si, nao para medir performance absoluta.

## Universo e grupos

- **612 listings** com `tem_inferencia` em jan ou fev.
- Performance = `proxy_receita_jf = dias_reservados(jan+fev) x diaria_media(jan+fev)`.
- Estratificado por perfil (`casa*` num estrato so). `bottom` = proxy 0; `top` = top 20% por proxy dentro do estrato; `meio` = resto.

| estrato               |   top |   meio |   bottom |   total |
|:----------------------|------:|-------:|---------:|--------:|
| apartamento 2q        |    37 |     65 |       79 |     181 |
| apartamento 3q        |    58 |    119 |      113 |     290 |
| apartamento 4q+       |     8 |      6 |       22 |      36 |
| apartamento Studio/1q |    18 |     52 |       18 |      88 |
| casa (todas)          |     4 |      2 |       11 |      17 |

- Totais: top **125** · meio **244** · bottom **243**.

## Composicao dos grupos (confounding — ja mitigado pela estratificacao)

**top/bottom por perfil:**
| perfil                |   bottom |   top |
|:----------------------|---------:|------:|
| apartamento 2q        |       79 |    37 |
| apartamento 3q        |      113 |    58 |
| apartamento 4q+       |       22 |     8 |
| apartamento Studio/1q |       18 |    18 |
| casa 2q               |        4 |     1 |
| casa 3q               |        1 |     0 |
| casa 4q+              |        6 |     3 |

**top/bottom por bairro:**
| suburb                  |   bottom |   top |
|:------------------------|---------:|------:|
| Canto da Praia          |        2 |     1 |
| Casa Branca             |        1 |     0 |
| Centro                  |       38 |    36 |
| Ilhota                  |        1 |     0 |
| Meia Praia              |      170 |    74 |
| Morretes                |       27 |    10 |
| Sertão do Trombudo      |        0 |     1 |
| Sertãozinho             |        1 |     1 |
| Tabuleiro dos Oliveiras |        2 |     2 |
| Várzea                  |        1 |     0 |

## Top vs bottom — atributos

_`bool` = fracao com True (Fisher). `num` = media (Mann-Whitney); mediana entre parenteses. Ratings filtrados > 0. ★ = p < 0,05._

| atributo                   | tipo   |   top_n |   bottom_n | top             | bottom         |   dif_% |     p | sig   |
|:---------------------------|:-------|--------:|-----------:|:----------------|:---------------|--------:|------:|:------|
| is_superhost               | bool   |     125 |        243 | 0.46            | 0.44           |       3 | 0.912 |       |
| can_instant_book           | bool   |     123 |        243 | 0.42            | 0.32           |      32 | 0.064 |       |
| is_guest_favorite          | bool   |     125 |        243 | 0.55            | 0.64           |     -14 | 0.114 |       |
| is_professional            | bool   |     123 |        243 | 0.32            | 0.20           |      57 | 0.019 | ★     |
| is_new_listing             | bool   |      56 |         87 | 0.11            | 0.02           |     366 | 0.057 |       |
| sem_avaliacao              | bool   |     125 |        243 | 0.02            | 0.02           |      -3 | 1     |       |
| picture_count              | num    |     125 |        243 | 23.55 (20.0)    | 25.33 (23.0)   |      -7 | 0.08  |       |
| n_amenidades               | num    |     125 |        243 | 34.30 (34.0)    | 29.19 (30.0)   |      18 | 0.003 | ★     |
| number_of_reviews          | num    |     125 |        243 | 25.78 (16.0)    | 25.12 (16.0)   |       3 | 0.49  |       |
| number_of_bathrooms        | num    |     125 |        243 | 2.09 (2.0)      | 2.28 (2.0)     |      -8 | 0.129 |       |
| number_of_beds             | num    |     125 |        243 | 3.59 (3.0)      | 3.83 (3.0)     |      -6 | 0.146 |       |
| number_of_guests           | num    |     125 |        243 | 6.55 (6.0)      | 7.04 (6.0)     |      -7 | 0.189 |       |
| cleaning_fee               | num    |     125 |        243 | 264.08 (250.0)  | 264.93 (250.0) |      -0 | 0.593 |       |
| star_rating_host           | num    |     125 |        243 | 4.77 (4.9)      | 4.85 (4.9)     |      -2 | 0     | ★     |
| years_host                 | num    |     125 |        243 | 5.21 (6.0)      | 4.52 (5.0)     |      15 | 0.01  | ★     |
| months_host                | num    |     125 |        243 | 3.55 (2.0)      | 3.47 (2.0)     |       2 | 0.923 |       |
| number_of_reviews_host     | num    |     125 |        243 | 10355.45 (61.0) | 3818.77 (40.0) |     171 | 0.001 | ★     |
| star_rating                | num    |     122 |        237 | 4.89 (4.9)      | 4.91 (4.9)     |      -0 | 0.077 |       |
| guest_satisfaction_overall | num    |     122 |        237 | 4.34 (4.0)      | 4.42 (4.0)     |      -2 | 0.155 |       |
| location_rating            | num    |     122 |        237 | 4.92 (4.9)      | 4.93 (5.0)     |      -0 | 0.152 |       |
| value_rating               | num    |     122 |        237 | 4.82 (4.8)      | 4.86 (4.9)     |      -1 | 0.057 |       |
| cleanliness_rating         | num    |     122 |        237 | 4.85 (4.9)      | 4.86 (4.9)     |      -0 | 0.327 |       |
| accuracy_rating            | num    |     122 |        237 | 4.91 (4.9)      | 4.91 (4.9)     |      -0 | 0.378 |       |
| checkin_rating             | num    |     122 |        237 | 4.92 (5.0)      | 4.94 (5.0)     |      -0 | 0.215 |       |
| communication_rating       | num    |     122 |        237 | 4.93 (5.0)      | 4.95 (5.0)     |      -0 | 0.818 |       |

## Amenidades — top vs bottom

_Baldes canonicos (agrupam variantes de texto). `pct_top`/`pct_bottom` = % dos listings do grupo com a amenidade (top n=125, bottom n=243). `dif_pp` = pontos percentuais top − bottom. Fisher exato; ★ = p < 0,05. Ordenado por `dif_pp`._

| amenidade         |   prevalencia_pct |   pct_top |   pct_bottom |   dif_pp |   razao |   fisher_p | ★   |   spearman_rho |
|:------------------|------------------:|----------:|-------------:|---------:|--------:|-----------:|:----|---------------:|
| sala_jogos        |              19.9 |      29.6 |          8.6 |     21   |    3.43 |      0     | ★   |          0.173 |
| secador_cabelo    |              58   |      64.8 |         46.9 |     17.9 |    1.38 |      0.001 | ★   |          0.147 |
| extintor          |              47.2 |      56   |         39.1 |     16.9 |    1.43 |      0.003 | ★   |          0.117 |
| academia          |              15.4 |      20.8 |          5.8 |     15   |    3.61 |      0     | ★   |          0.156 |
| roupa_cama_extra  |              58.8 |      64.8 |         50.6 |     14.2 |    1.28 |      0.011 | ★   |          0.119 |
| cafeteira         |              53.8 |      60.8 |         46.9 |     13.9 |    1.3  |      0.015 | ★   |          0.123 |
| piscina           |              18.3 |      23.2 |          9.5 |     13.7 |    2.45 |      0.001 | ★   |          0.121 |
| elevador          |              70.6 |      77.6 |         64.2 |     13.4 |    1.21 |      0.009 | ★   |          0.115 |
| detector_fumaca   |              24.7 |      27.2 |         14.8 |     12.4 |    1.84 |      0.005 | ★   |          0.135 |
| forno             |              69.3 |      77.6 |         66.3 |     11.3 |    1.17 |      0.03  | ★   |          0.105 |
| ferro_passar      |              79.2 |      83.2 |         73.3 |      9.9 |    1.14 |      0.037 | ★   |          0.103 |
| espaco_trabalho   |              28.3 |      32   |         22.6 |      9.4 |    1.41 |      0.059 |     |          0.078 |
| fogao             |              76.3 |      82.4 |         73.3 |      9.1 |    1.12 |      0.053 |     |          0.084 |
| entrada_privada   |              19   |      23.2 |         14.8 |      8.4 |    1.57 |      0.06  |     |          0.09  |
| microondas        |              79.7 |      82.4 |         74.1 |      8.3 |    1.11 |      0.089 |     |          0.105 |
| sauna             |              10.6 |      13.6 |          5.3 |      8.3 |    2.54 |      0.009 | ★   |          0.093 |
| varanda_patio     |              38.6 |      44   |         35.8 |      8.2 |    1.23 |      0.142 |     |          0.073 |
| loucas_utensilios |              90.7 |      95.2 |         87.2 |      8   |    1.09 |      0.017 | ★   |          0.091 |
| cameras_seguranca |              14.9 |      19.2 |         11.5 |      7.7 |    1.67 |      0.057 |     |          0.071 |
| geladeira         |              79.9 |      85.6 |         78.2 |      7.4 |    1.09 |      0.096 |     |          0.075 |
| familia_bebe      |              10.3 |      13.6 |          6.6 |      7   |    2.07 |      0.033 | ★   |          0.099 |
| freezer           |              26.8 |      29.6 |         23.9 |      5.7 |    1.24 |      0.258 |     |          0.06  |
| frigobar          |              10.1 |      10.4 |          5.3 |      5.1 |    1.94 |      0.087 |     |          0.075 |
| aquecimento       |              12.9 |      15.2 |         10.3 |      4.9 |    1.48 |      0.178 |     |          0.066 |
| churrasqueira     |              86.3 |      87.2 |         83.1 |      4.1 |    1.05 |      0.362 |     |          0.078 |
| estadia_longa     |              34.3 |      33.6 |         29.6 |      4   |    1.13 |      0.476 |     |          0.051 |
| secadora          |              18.5 |      19.2 |         16.5 |      2.7 |    1.17 |      0.562 |     |          0.05  |
| ar_condicionado   |              99.3 |     100   |         98.8 |      1.2 |    1.01 |      0.554 |     |          0.067 |
| tv                |              99   |     100   |         98.8 |      1.2 |    1.01 |      0.554 |     |          0.036 |
| estacionamento    |              94.6 |      96.8 |         96.3 |      0.5 |    1.01 |      1     |     |         -0.019 |
| maquina_lavar     |              96.6 |      97.6 |         97.1 |      0.5 |    1    |      1     |     |         -0.005 |
| wifi              |             100   |     100   |        100   |      0   |    1    |      1     |     |        nan     |
| acesso_praia      |              63.6 |      62.4 |         63   |     -0.6 |    0.99 |      0.91  |     |         -0.003 |
| vista_mar         |              43   |      45.6 |         46.5 |     -0.9 |    0.98 |      0.912 |     |         -0.02  |
| cozinha           |              97.2 |      97.6 |         99.6 |     -2   |    0.98 |      0.116 |     |         -0.057 |
| self_checkin      |              20.8 |      17.6 |         23.5 |     -5.9 |    0.75 |      0.228 |     |         -0.054 |
| pet_friendly      |              47.4 |      46.4 |         52.3 |     -5.9 |    0.89 |      0.322 |     |         -0.051 |

**Se destacam no TOP** (mais comuns nos melhores, dif_pp ≥ +5): sala_jogos (+21pp★), secador_cabelo (+18pp★), extintor (+17pp★), academia (+15pp★), roupa_cama_extra (+14pp★), cafeteira (+14pp★), piscina (+14pp★), elevador (+13pp★)

**Mais comuns no BOTTOM** (dif_pp ≤ −5): self_checkin (-6pp), pet_friendly (-6pp)

_14 de 37 baldes com p < 0,05 no teste top/bottom. Amenidade e texto auto-declarado e inconsistente; os baldes sao aproximados._

**Leitura:** o que separa top de bottom sao **amenidades de lazer de condominio** — `sala_jogos` (+21pp, 3,4x), `academia` (+15pp, 3,6x), `piscina` (+14pp, 2,5x), `sauna`, `elevador` — mais um bloco de itens de unidade bem-equipada (`secador_cabelo`, `cafeteira`, `roupa_cama_extra`, `forno`, `ferro_passar`) e de seguranca (`extintor`, `detector_fumaca`). Sao marcadores de **predio novo/grande + operacao profissional**, nao causas isoladas — andam junto com `n_amenidades` alto e `is_professional`. Itens 'de base' (wifi, ar-condicionado, TV, estacionamento, cozinha, maquina de lavar) estao em ~95-100% dos dois grupos e nao discriminam. **`vista_mar` e `acesso_praia` praticamente nao diferem** entre top e bottom.

## Correlacoes (Spearman) de cada variavel com `proxy_receita_jf` (n=612)

| variavel                   |   spearman_rho |   p_valor |   n |
|:---------------------------|---------------:|----------:|----:|
| is_new_listing             |          0.152 |     0.024 | 221 |
| star_rating_host           |         -0.14  |     0     | 612 |
| n_amenidades               |          0.137 |     0.001 | 612 |
| number_of_reviews_host     |          0.127 |     0.002 | 612 |
| is_professional            |          0.105 |     0.009 | 608 |
| can_instant_book           |          0.099 |     0.015 | 608 |
| years_host                 |          0.089 |     0.029 | 612 |
| picture_count              |         -0.065 |     0.11  | 612 |
| star_rating                |         -0.061 |     0.137 | 599 |
| number_of_bathrooms        |         -0.058 |     0.153 | 612 |
| guest_satisfaction_overall |         -0.056 |     0.174 | 599 |
| value_rating               |         -0.051 |     0.215 | 599 |
| number_of_guests           |         -0.05  |     0.213 | 612 |
| number_of_beds             |         -0.046 |     0.258 | 612 |
| accuracy_rating            |         -0.045 |     0.276 | 599 |
| location_rating            |         -0.04  |     0.329 | 599 |
| checkin_rating             |         -0.033 |     0.421 | 599 |
| months_host                |         -0.028 |     0.492 | 612 |
| is_guest_favorite          |         -0.025 |     0.537 | 612 |
| sem_avaliacao              |         -0.022 |     0.581 | 612 |
| number_of_reviews          |         -0.02  |     0.628 | 612 |
| cleaning_fee               |         -0.016 |     0.7   | 612 |
| communication_rating       |         -0.007 |     0.862 | 599 |
| cleanliness_rating         |         -0.007 |     0.864 | 599 |
| is_superhost               |          0.006 |     0.876 | 612 |

## Regressao — `OLS( log1p(proxy_receita_jf) ~ atributos_z + bool + C(perfil) + C(suburb) )`

- **N = 612** · **R² = 0.116**. Coeficientes `_z` = efeito de +1 desvio-padrao na variavel sobre `log1p(proxy)`; `_f` = efeito do booleano (0→1).
- **Ressalvas**: `star_rating`/`guest_satisfaction`/`number_of_reviews`/`sem_avaliacao` resultam de reservas passadas → possivel **causalidade reversa**. `number_of_reviews` e `sem_avaliacao` sao quase colineares (SE inflado). 40% de zeros em `proxy` → OLS em `log1p` e aproximacao.

| termo                    |   coef |   erro_padrao |   p_valor | padronizado   |
|:-------------------------|-------:|--------------:|----------:|:--------------|
| sem_avaliacao_f[T.True]  | -2.433 |         1.278 |     0.057 | False         |
| is_new_listing_f         |  1.567 |         1.377 |     0.255 | False         |
| is_professional_f        | -1.137 |         0.658 |     0.085 | False         |
| number_of_reviews_host_z |  1.108 |         0.366 |     0.003 | True          |
| is_superhost_f           |  0.694 |         0.404 |     0.086 | False         |
| n_amenidades_z           |  0.603 |         0.179 |     0.001 | True          |
| can_instant_book_f       | -0.414 |         0.431 |     0.337 | False         |
| number_of_beds_z         | -0.316 |         0.259 |     0.223 | True          |
| number_of_bathrooms_z    | -0.241 |         0.245 |     0.327 | True          |
| number_of_guests_z       | -0.204 |         0.314 |     0.515 | True          |
| gsat_z                   | -0.174 |         0.182 |     0.338 | True          |
| years_host_z             |  0.114 |         0.195 |     0.559 | True          |
| cleaning_fee_z           | -0.092 |         0.201 |     0.646 | True          |
| is_guest_favorite_f      |  0.045 |         0.388 |     0.907 | False         |
| number_of_reviews_z      |  0.041 |         0.198 |     0.835 | True          |
| picture_count_z          | -0.038 |         0.209 |     0.857 | True          |
| star_rating_host_z       | -0.036 |         0.178 |     0.841 | True          |

<details><summary>Controles C(perfil) / C(suburb)</summary>

| termo                                |   coef |   p_valor |
|:-------------------------------------|-------:|----------:|
| C(perfil)[T.apartamento 3q]          |  1.252 |     0.015 |
| C(perfil)[T.apartamento 4q+]         |  0.24  |     0.819 |
| C(perfil)[T.apartamento Studio/1q]   | -0.065 |     0.927 |
| C(perfil)[T.casa 2q]                 |  0.679 |     0.688 |
| C(perfil)[T.casa 3q]                 | -3.172 |     0.439 |
| C(perfil)[T.casa 4q+]                | -0.046 |     0.984 |
| C(suburb)[T.Casa Branca]             |  1.085 |     0.743 |
| C(suburb)[T.Centro]                  |  2.025 |     0.397 |
| C(suburb)[T.Ilhota]                  | -1.019 |     0.843 |
| C(suburb)[T.Meia Praia]              |  1.192 |     0.614 |
| C(suburb)[T.Morretes]                |  0.407 |     0.866 |
| C(suburb)[T.Sertão do Trombudo]      |  6.549 |     0.206 |
| C(suburb)[T.Sertãozinho]             |  7.713 |     0.103 |
| C(suburb)[T.Tabuleiro dos Oliveiras] |  3.082 |     0.26  |
| C(suburb)[T.Várzea]                  | -0.242 |     0.963 |

</details>

## Interpretacao

- **Os atributos explicam pouco da demanda observada**: R² = 0.116. O que domina e o **perfil** (ex.: `apartamento 3q` tem coef +1,25, p=0,015) e o bairro (dummies grandes mas ruidosos, poucos significativos) — coerente com as etapas 3–4 serem no nivel `bairro x perfil`.
- **Sinais 'de qualidade' NAO separam top de bottom** dentro do perfil: `is_superhost` 46% vs 44% (n.s.), `is_guest_favorite` ate MAIOR no bottom (64% vs 55%), e nenhuma nota de hospede (`star_rating`, `location_rating`, ...) e significativa.
- **O que aparece** (efeito pequeno): mais amenidades (`n_amenidades` +18%, coef z +0,60 p=0,001), gestao profissional (`is_professional` +57%), e host de alto volume (`number_of_reviews_host`: mediana 61 vs 40 — puxado por gestoras grandes tipo Seazone). `can_instant_book` correlaciona +0,10 mas nao passa no teste top/bottom.
- Diferencas com p baixo mas **magnitude irrelevante** (ratings ~4,8–4,9 nos dois grupos): significancia estatistica != relevancia pratica dado n grande.

## Achados-chave (top vs bottom, significativos)

- **number_of_reviews_host**: top 10355.4 vs bottom 3818.8 (+171%, p=0.001) — MAIOR no top.
- **is_professional**: top 32% vs bottom 20% (p=0.019) — MAIOR no top.
- **n_amenidades**: top 34.3 vs bottom 29.2 (+18%, p=0.003) — MAIOR no top.
- **years_host**: top 5.2 vs bottom 4.5 (+15%, p=0.010) — MAIOR no top.
- **star_rating_host**: top 4.8 vs bottom 4.8 (-2%, p=0.000) — MENOR no top.

## Conferencia

- Soma dos grupos = 612 (esperado 612).
- `bottom` com proxy > 0: 0 (esperado 0). `top` com proxy == 0: 0 (esperado 0).
- Recontagem: superhosts no top = 57 de 125.

## Arquivos gravados
- data/processed/performance_listing.parquet  (612 linhas x 34 colunas)
- data/processed/caracteristicas_top_bottom.parquet  (25 linhas x 13 colunas)
- data/processed/caracteristicas_correlacoes.parquet  (25 linhas x 4 colunas)
- data/processed/caracteristicas_regressao.parquet  (33 linhas x 7 colunas)
- data/processed/caracteristicas_amenidades.parquet  (37 linhas x 10 colunas)
- data/processed/amenidades_listing.parquet  (612 linhas x 38 colunas)