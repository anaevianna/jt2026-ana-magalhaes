# Relatorio — Teste da tese dos compactos no Centro (Etapa 6)

_Gerado em 2026-08-27 23:36. Consolida ROI (Etapa 4), demanda observada (Etapa 2) e caracteristicas (Etapa 5). Nao recalcula nada._

> ## AVISO IMPORTANTE — a ocupacao inferida (Etapa 2) e APENAS REFERENCIA
> 
> Toda ocupacao/`dias_reservados` aqui mede so reservas feitas entre 06 e 20/jan/2025. Serve para comparar perfis entre si, nao como taxa real. Payback e yield usam a receita projetada (Etapa 3), com ocupacao de **benchmark de mercado** por banda sazonal.

## A tese

> *"Apartamentos compactos (studio/1q) na regiao do Centro seriam a aposta mais eficiente."*

**Da para testar** com os dados: posicao do `Centro x apartamento Studio/1q` no ranking de payback/yield; vantagem de preco de entrada; taxa de reserva de curto prazo; custo fixo (condominio).  
**Nao da para testar**: se "compactos seguram melhor na baixa temporada" — a janela observada tem 14 dias e nao permite inferir sazonalidade. Em vez disso olhamos a **demanda de curto prazo** (ocupacao observada de janeiro).

## Checagem de amostra (enunciado: studio/1q = 14% do Airbnb, 5% do VivaReal)

- `apartamento Studio/1q`: **6.1%** do Airbnb (`details`), **2.0%** do VivaReal. Incluindo `casa Studio/1q`: 13.6% / 2.1%.
- Celula-foco `Centro x Studio/1q`: lado Airbnb **n=69 com inferencia**, lado VivaReal **fino (n=22 anuncios de venda)** → a mediana de preco de entrada e fragil. Faixa p25–p75: R$ 652,500 – R$ 980,000.
- **Concentracao de proprietario**: dos 69 listings de `Centro x Studio/1q`, **78% sao de um unico owner** (apenas 12 owners distintos) — e o `owner_id` da propria **Seazone**. A referencia `Centro x 2q` tem 28 owners (maior: 40%). Ou seja, a celula-foco mede em boa parte a **carteira gerida da propria Seazone** em poucos predios — o teste da tese e parcialmente auto-referente.

## Comparativo multidimensional

| metrica                        | Centro - apartamento Studio/1q   | Centro - apartamento 2q   | Meia Praia - apartamento Studio/1q   | Centro - apartamento 3q   | Morretes - apartamento 2q   |
|:-------------------------------|:---------------------------------|:--------------------------|:-------------------------------------|:--------------------------|:----------------------------|
| n com inferencia (Airbnb)      | 69                               | 47                        | 17                                   | 31                        | 32                          |
| n anuncios (VivaReal)          | 22                               | 89                        | 58                                   | 437                       | 1037                        |
| confiavel (1=sim)              | 1                                | 1                         | 1                                    | 1                         | 1                           |
| preco aquisicao (mediana)      | R$ 890,000                       | R$ 1,150,000              | R$ 877,500                           | R$ 2,100,000              | R$ 790,000                  |
| preco p25                      | R$ 652,500                       | R$ 889,000                | R$ 757,000                           | R$ 1,750,000              | R$ 680,000                  |
| preco p75                      | R$ 980,000                       | R$ 1,550,000              | R$ 1,003,755                         | R$ 2,790,000              | R$ 879,740                  |
| condominio/mes                 | R$ 500                           | R$ 500                    | R$ 728                               | R$ 687                    | R$ 350                      |
| IPTU/ano (premissa)            | R$ 1,335                         | R$ 1,725                  | R$ 1,316                             | R$ 3,150                  | R$ 1,185                    |
| cleaning_fee (perfil, repasse) | R$ 180                           | R$ 220                    | R$ 180                               | R$ 290                    | R$ 220                      |
| diaria base (alta temp.)       | R$ 485                           | R$ 705                    | R$ 560                               | R$ 918                    | R$ 561                      |
| fator de demanda               | 1.14                             | 1.22                      | 1.13                                 | 1.08                      | 0.86                        |
| receita bruta anual (base)     | R$ 87,101                        | R$ 135,786                | R$ 100,004                           | R$ 156,256                | R$ 76,721                   |
| receita liquida anual (base)   | R$ 59,733                        | R$ 96,830                 | R$ 66,957                            | R$ 108,923                | R$ 53,690                   |
| payback anos (base)            | 14.9                             | 11.9                      | 13.1                                 | 19.3                      | 14.7                        |
| payback meses (conserv)        | 205                              | 162                       | 181                                  | 265                       | 202                         |
| payback meses (base)           | 179                              | 143                       | 157                                  | 231                       | 177                         |
| payback meses (otim)           | 162                              | 133                       | 141                                  | 204                       | 156                         |
| yield liquido a.a. (base)      | 6.7%                             | 8.4%                      | 7.6%                                 | 5.2%                      | 6.8%                        |
| ocupacao mediana jan (obs.)    | 0.67                             | 0.41                      | 0.83                                 | 0.40                      | 0.00                        |
| dias reservados jan+fev (obs.) | 446                              | 320                       | 105                                  | 152                       | 146                         |

## Ranking de payback — celulas confiaveis (cenario base)

|   # | cell                               |   n_com_inferencia |   n_viva | preco_aquisicao   |   payback_anos_base |   yield_liquido_base | foco   |
|----:|:-----------------------------------|-------------------:|---------:|:------------------|--------------------:|---------------------:|:-------|
|   1 | Centro - apartamento 2q            |                 47 |       89 | R$ 1,150,000      |                11.9 |                  8.4 |        |
|   2 | Meia Praia - apartamento Studio/1q |                 17 |       58 | R$ 877,500        |                13.1 |                  7.6 |        |
|   3 | Morretes - apartamento 2q          |                 32 |     1037 | R$ 790,000        |                14.7 |                  6.8 |        |
|   4 | Centro - apartamento Studio/1q     |                 69 |       22 | R$ 890,000        |                14.9 |                  6.7 | <<<    |
|   5 | Meia Praia - apartamento 2q        |                 92 |      243 | R$ 1,080,000      |                18.7 |                  5.4 |        |
|   6 | Centro - apartamento 3q            |                 31 |      437 | R$ 2,100,000      |                19.3 |                  5.2 |        |
|   7 | Meia Praia - apartamento 3q        |                247 |     1697 | R$ 1,885,000      |                22.3 |                  4.5 |        |
|   8 | Meia Praia - apartamento 4q+       |                 34 |     1405 | R$ 3,700,000      |                37.6 |                  2.7 |        |

`Centro x apartamento Studio/1q` = **4o de 8** entre as confiaveis.

## Demanda de curto prazo por perfil (ocupacao observada de janeiro, todos os bairros)

| perfil                |   ocup_mediana_jan |
|:----------------------|-------------------:|
| apartamento Studio/1q |              0.667 |
| apartamento 2q        |              0.25  |
| apartamento 3q        |              0.333 |
| apartamento 4q+       |              0     |
_`apartamento Studio/1q` tem a maior taxa de reserva de curtissimo prazo — coerente com a tese (compacto = mais liquido)._

## Amenidades 'de top performer' na celula-foco vs universo

| amenidade   |   % Centro Studio/1q |   % universo (612) |
|:------------|---------------------:|-------------------:|
| sala_jogos  |                 89.9 |               19.9 |
| academia    |                 91.3 |               15.4 |
| piscina     |                 94.2 |               18.3 |
| elevador    |                 94.2 |               70.6 |
| sauna       |                 68.1 |               10.6 |
_Os Studio/1q do Centro estao **muito ACIMA** do universo nas amenidades de lazer de condominio (piscina 94% vs 18%, academia 91% vs 15%, sala de jogos 90% vs 20%) — sao unidades pequenas em torres novas com estrutura completa. **Ponto a favor da tese** (o perfil carrega os atributos que mais correlacionam com reserva na Etapa 5). Ressalva: isso reflete a carteira concentrada (~78% de um owner, poucos predios) — nao e propriedade geral de "studio no Centro"._

## A favor da tese

- **Menor ticket de entrada do Centro**: mediana R$ 890,000 (vs R$ 1,150,000 do 2q e R$ 2,100,000 do 3q).
- **Maior demanda de curto prazo**: ocupacao mediana de janeiro 0.67 vs 0.25 (2q) e 0.33 (3q).
- **`cleaning_fee` menor**: R$ 180 vs R$ 220 do 2q (e repasse — menos atrito por reserva curta).
- Unidades pequenas (Studio/1q + 2q) na faixa Centro/Meia Praia ocupam o **topo do ranking** de payback confiavel (Centro - apartamento 2q, Meia Praia - apartamento Studio/1q, Morretes - apartamento 2q, Centro - apartamento Studio/1q).

## Contra / a refinar

- **`Centro x apartamento 2q` paga-se mais rapido**: 11.9 anos vs 14.9 do Studio/1q (base) — o Studio/1q e **25% mais lento**.
- O 2q gera **quase o dobro da receita liquida** (R$ 96,830/ano vs R$ 59,733) com **condominio igual** (R$ 500 = R$ 500) e entrada so ~29% maior.
- **O Studio/1q rende melhor em Meia Praia** (13.1 anos) do que no Centro (14.9) → "no Centro" nao e onde o Studio/1q e mais eficiente.
- **Celula-foco pouco representativa**: 78% dos listings sao de um unico owner (a Seazone), em poucos predios; amostra de venda fina (n_viva 22). O sinal e mais "a carteira atual da Seazone" do que "o mercado de studios do Centro".

## Posicao

**A tese esta direcionalmente correta, mas precisa de refinamento.** A logica de fundo — unidade compacta, ticket baixo, alta liquidez — se confirma: as quatro melhores combinacoes confiaveis por payback sao todas de 1–2 quartos (Centro - apartamento 2q, Meia Praia - apartamento Studio/1q, Morretes - apartamento 2q, Centro - apartamento Studio/1q), e o `apartamento Studio/1q` tem a maior taxa de reserva de curto prazo observada (ocupacao mediana de janeiro 67% vs ~25% dos demais perfis) e o menor ticket de entrada no Centro (mediana R$ 890,000). Porem, restringir a recomendacao a *Studio/1q no Centro* deixa retorno na mesa: o `apartamento 2q no Centro` paga-se em ~11.9 anos (cenario base) contra ~14.9 do Studio/1q (25% mais rapido), porque gera quase o dobro da receita liquida (R$ 96,830 vs R$ 59,733/ano) com condominio identico (R$ 500/mes) e entrada so ~29% maior. Alem disso o Studio/1q rende melhor em Meia Praia (13.1 anos) que no Centro. **Recomendacao**: manter a logica da tese, mas priorizar o **2 quartos no Centro** como aposta principal e o **Studio/1q (Centro ou Meia Praia)** como opcao de menor capital. **Ressalvas**: a celula `Centro x Studio/1q` e ~78% da carteira de um unico owner (a propria Seazone), em poucos predios de estrutura completa — o teste e parcialmente auto-referente e nao representa o mercado geral de studios do Centro; a amostra de venda e fina (22 anuncios); toda a ocupacao usada e referencia da janela de 06–20/jan/2025, nao taxa real; e os atributos do imovel explicam pouco da demanda (Etapa 5, R²=0,12) — o que decide e perfil x localizacao.

## Conferencia

- payback_meses_base — foco 179 · ref 143 (bate com roi_bairro_perfil).
- `tese_compactos.parquet`: 20 metricas x 5 celulas.
