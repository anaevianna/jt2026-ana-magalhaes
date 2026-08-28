# Relatório — Recomendação de investimento short stay em Itapema (SC)

Hackathon Jovens Talentos AI Builder 2026 — Seazone.
Pipeline reproduzível (`python run_all.py`); relatórios de apoio em `outputs/reports/` (um por
etapa); visualizações em `dashboard/index.html`.

---

## ⚠️ Ressalva central sobre ocupação — ler antes dos números

Os dados de disponibilidade (`Price_AV`) são **3 capturas de calendário em janeiro/2025** (dias
06, 07 e 20). A partir delas inferimos "reserva" quando uma data futura some entre a primeira e a
última captura. Isso mede **apenas as reservas efetivadas na janela de ~14 dias de scraping**, para
datas que já estavam publicadas em 06/jan.

**Consequências:**

- A "ocupação inferida" **não é a taxa de ocupação real** do imóvel — pode ser bem maior ou menor.
- Quanto mais distante o mês, menor a fração de reservas que cai nessa janela: **janeiro (parcial)
  e fevereiro** têm sinal aproveitável; **março e abril praticamente não têm** (o calendário até
  se expandiu no período — mais datas foram abertas do que reservadas).
- Por isso a ocupação usada no cálculo de retorno **não vem dos dados**: vem de **benchmarks de
  mercado** por banda sazonal (detalhe adiante), e o sinal observado entra só como **fator de
  demanda relativo** entre perfis/bairros.

Todo número de payback/receita neste relatório é uma **mediana de mercado por combinação
`bairro × perfil`**, em 3 cenários — não a projeção de um imóvel específico.

---

## 1. Resumo executivo

**Comprar hoje: apartamento de 2 quartos no Centro de Itapema.** É a combinação com melhor retorno
entre as que têm amostra sólida dos dois lados (anúncios de Airbnb *e* de venda): payback de
**~11,9 anos** no cenário base (faixa ~11,1–13,5 anos), yield líquido de **~8,4% a.a.** sobre o
valor investido, com ticket de entrada mediano de **R$ 1,15 mi**.

**Alternativa de menor capital:** apartamento **Studio/1 quarto** — no Centro (~R$ 890 mil, payback
~14,9 anos) ou em **Meia Praia** (~R$ 878 mil, payback ~13,1 anos), que rende um pouco melhor que o
Studio no Centro.

**O que evitar:** 3 e 4+ quartos. O payback do `apartamento 4q+` passa de **37 anos** — o preço de
venda em Itapema é alto demais frente à receita de temporada para unidades grandes.

**Contexto importante:** o payback é longo em *todo* o mercado analisado (12 a 38 anos nas células
confiáveis). Itapema tem preço de venda elevado; short stay aqui é uma tese de **renda + valorização
de longo prazo**, não de retorno rápido. O que discrimina as opções é o **perfil** do imóvel, não
tanto o bairro.

### Tabela decisória — 8 combinações com amostra sólida (`bairro × perfil`)

Ordenadas por payback (cenário base). "n Airbnb" = listings com sinal de demanda; "n venda" =
anúncios no VivaReal.

| # | Bairro · Perfil | Preço mediano | Condo/mês | Receita líq./ano (base) | **Payback (anos)** — faixa | Yield líq. a.a. | n Airbnb / n venda |
|--:|---|--:|--:|--:|--:|--:|--:|
| 1 | **Centro · apto 2q** | R$ 1.150.000 | R$ 500 | R$ 96.830 | **11,9** (11,1–13,5) | 8,4% | 47 / 89 |
| 2 | Meia Praia · apto Studio/1q | R$ 877.500 | R$ 728 | R$ 66.957 | **13,1** (11,8–15,1) | 7,6% | 17 / 58 |
| 3 | Morretes · apto 2q | R$ 790.000 | R$ 350 | R$ 53.690 | **14,7** (13,0–16,8) | 6,8% | 32 / 1.037 |
| 4 | Centro · apto Studio/1q | R$ 890.000 | R$ 500 | R$ 59.733 | **14,9** (13,5–17,1) | 6,7% | 69 / 22 |
| 5 | Meia Praia · apto 2q | R$ 1.080.000 | R$ 500 | R$ 57.863 | **18,7** (16,4–21,4) | 5,4% | 92 / 243 |
| 6 | Centro · apto 3q | R$ 2.100.000 | R$ 687 | R$ 108.923 | **19,3** (17,0–22,1) | 5,2% | 31 / 437 |
| 7 | Meia Praia · apto 3q | R$ 1.885.000 | R$ 650 | R$ 84.588 | **22,3** (19,6–25,6) | 4,5% | 247 / 1.697 |
| 8 | Meia Praia · apto 4q+ | R$ 3.700.000 | R$ 1.000 | R$ 98.293 | **37,6** (33,0–43,5) | 2,7% | 34 / 1.405 |

---

## 2. Metodologia (resumo)

**Dados** (5 CSVs, mantidos como star schema, sem tabelão): 4.441 anúncios de Airbnb
(`Details` + `Mesh` de localização + `Hosts`), ~119 mil registros de preço/disponibilidade
(`Price_AV`, 3 capturas) e 8.044 anúncios de venda (`VivaReal`, após limpeza). Chave entre Airbnb e
venda: **bairro + perfil** (não há chave direta).

**`perfil`** = `tipo de imóvel` (apartamento / casa) + faixa de quartos (**Studio/1q, 2q, 3q, 4q+**).

**Pipeline (7 etapas, cada uma com relatório próprio em `outputs/reports/`):**

1. Descoberta de inconsistências → 2. Limpeza (grafias de bairro normalizadas, tipos, flags) →
3. Métricas base observadas (diária mediana, ocupação inferida, dias reservados por
`bairro × perfil × mês`) → 4. **Anualização** (receita bruta projetada 12 meses) →
5. **ROI / payback** → 6. Teste da tese dos compactos → 7. Relatório + dashboards.

**Premissas de receita (Etapa 4)** — mesma "forma" sazonal para todas as células; o que varia por
célula é a diária-base observada e o fator de demanda:

| Banda | Meses | Ocupação de mercado (conserv. / **base** / otim.) | Índice de diária (jan = 1,00) |
|---|---|---|---|
| Alta | dez, jan, fev | 70% / **80%** / 90% | 1,00 / 0,94 / 1,00 |
| Ombro | mar, nov | 50% / **55%** / 62% | 0,82 / 0,80 |
| Baixa | abr–out | 40% / **45%** / 50% | 0,58–0,69 (jul 0,66) |

Fontes: ABIH-SC (~72% média hoteleira, picos de 95%; ~45% na baixa), dados de aluguel por temporada
em Itapema/Florianópolis, Secretaria de Turismo de Itapema. Índice de diária jan–abr calibrado nos
dados observados; mai–dez extrapolado com desconto de baixa ~40%.

- **Fator de demanda** por `bairro × perfil` = média de `dias_reservados` de jan+fev da célula ÷
  mediana entre células (≈ 3,45), limitado a **0,6–1,4**. Multiplica a ocupação de mercado.

**Premissas de custo (Etapa 5)** sobre a receita bruta:

- Taxas variáveis = **23%** (3% de taxa Airbnb do anfitrião + 20% de gestão Seazone, já incluindo
  manutenção).
- **IPTU** = 0,15% a.a. do preço de aquisição (o campo do VivaReal é esparso demais).
- **Condomínio** = mediana dos valores reais (> R$ 10) do `bairro × perfil` no VivaReal; valores
  vazios ou 0 são ignorados, sentinelas de R$ 1–10 recebem essa mediana.
- **`cleaning_fee`** = repasse ao hóspede → neutro (nem receita nem custo).
- **Não modelados** (o payback real tende a ser maior): água/luz/internet, seguro, contador,
  ITBI/cartório/reforma na compra, vacância além da ocupação de mercado, IR sobre aluguel.

Fórmulas: `receita_líquida_anual = receita_bruta × 0,77 − 12 × condomínio − IPTU`;
`payback_meses = preço ÷ (receita_líquida_anual ÷ 12)`; `yield_líquido = receita_líquida ÷ preço`.

**Confiabilidade:** uma célula é "confiável" quando tem **≥ 10 listings com sinal de demanda** e
**≥ 15 anúncios de venda**. Só **8 das 41 células** `bairro × perfil` passam nos dois cortes — elas
formam a tabela decisória. As demais são indicativas.

---

## 3. Pergunta 1 — Melhor perfil de imóvel

### Visão geral (marginal por perfil)

| Perfil | Preço mediano | Payback (anos, base) | Yield líq. a.a. | n Airbnb / n venda |
|---|--:|--:|--:|--:|
| casa 2q | R$ 570.000 | 7,3 | 13,6% | 7 / 233 *(amostra Airbnb fraca)* |
| **apartamento Studio/1q** | R$ 750.000 | **12,0** | 8,4% | 88 / 163 |
| **apartamento 2q** | R$ 814.000 | **12,1** | 8,3% | 181 / 1.829 |
| apartamento 3q | R$ 1.800.000 | 20,6 | 4,9% | 290 / 3.192 |
| apartamento 4q+ | R$ 3.610.000 | 40,6 | 2,5% | 36 / 2.313 |

**Leitura:** no nível de perfil, **Studio/1q e 2q empatam** (~12 anos de payback) e dominam. A cada
quarto a mais, o preço de compra sobe mais rápido do que a receita — o payback praticamente dobra
do 2q para o 3q, e dobra de novo do 3q para o 4q+. `casa 2q` aparece bem, mas com só 7 listings de
Airbnb com sinal — indicativo, não conclusivo.

### Por bairro (células confiáveis)

O perfil vencedor **muda pouco** entre bairros: é sempre o **2q** (Centro, Meia Praia, Morretes),
com o **Studio/1q** logo atrás. O 3q só compensa onde a diária é alta o bastante (Centro tem a
maior diária-base, ~R$ 918 para 3q) e ainda assim fica em 19–22 anos. Ver tabela decisória (seção 1).

---

## 4. Pergunta 2 — Melhor localização em receita

### Marginal por bairro

| Bairro | Preço mediano | Payback (anos, base) | Yield líq. a.a. | n Airbnb / n venda |
|---|--:|--:|--:|--:|
| Tabuleiro dos Oliveiras | R$ 795.000 | 7,9 | 12,6% | 9 / 133 *(no limite da confiança)* |
| Morretes | R$ 770.000 | 12,0 | 8,3% | 51 / 1.667 |
| Meia Praia | R$ 2.325.000 | 33,8 | 3,0% | 391 / 3.422 |
| Centro | R$ 2.600.000 | 34,1 | 2,9% | 150 / 999 |

**Cuidado com essa tabela:** a marginal por bairro é enganosa porque o preço mediano de Meia Praia
e Centro é puxado para cima pela grande oferta de 3q/4q à venda. Quando se fixa o **perfil**, Centro
e Meia Praia voltam ao topo:

- **Meia Praia** concentra o **volume** de operação (632 listings ativos, 3.422 anúncios de venda) e
  tem boa liquidez em todos os perfis pequenos.
- **Centro** tem a **maior demanda relativa** (fator de demanda 1,1–1,2 nos compactos vs 0,86–0,92
  de Meia Praia) e o **melhor payback** justamente nos compactos.
- **Morretes** é a opção de **ticket baixo** com payback competitivo (2q em ~14,7 anos).

Bairros com anúncios de venda mas **sem Airbnb** (Andorinha, Castelo Branco, Estreito) ficam fora
do cálculo de ROI — não há como estimar a receita.

---

## 5. Pergunta 3 — Características que explicam as melhores receitas

Comparamos os **top 20%** vs **bottom 20%** de listings por demanda observada de jan+fev
(`dias_reservados × diária`), **estratificado por perfil** (bottom = zero reservas detectadas), e
rodamos uma regressão de demanda com controles de perfil e bairro.

**Resultado principal: os atributos do anúncio explicam pouco da demanda (R² = 0,12).** O que
decide é **perfil × localização**, não o anúncio.

**O que NÃO separa top de bottom** (dentro do mesmo perfil):

- `is_superhost` — 46% no top vs 44% no bottom (não significativo).
- `is_guest_favorite` — até **maior no bottom** (64% vs 55%).
- Nenhuma nota de hóspede (`star_rating`, `location_rating`, `value_rating`, limpeza…) — todas
  ~4,8–4,9 nos dois grupos.
- **Vista para o mar / acesso à praia** — 45–46% e 62–63% nos dois grupos, sem diferença — num
  mercado de praia.

**O que aparece** (efeito pequeno, mas consistente e sempre na direção "mais no top"):

- **Amenidades de lazer de condomínio**: sala de jogos **30% vs 9%** (3,4×), academia 21% vs 6%
  (3,6×), piscina 23% vs 10% (2,5×), sauna, elevador. São marcadores de **prédio novo/grande + operação
  profissional**.
- **Nº total de amenidades**: 34 vs 29 (+18%).
- **Gestão profissional** (`is_professional`): 32% vs 20%.
- **Host de alto volume** de reviews: mediana 61 vs 40 — puxado por gestoras grandes (a Seazone
  aparece com ~41 mil reviews).

**Implicação operacional:** a alavanca de retorno está na **escolha de perfil e bairro**, não em
"caprichar no anúncio". Ter estrutura de lazer no prédio e operação profissional ajuda na margem,
mas o efeito é secundário.

---

## 6. Pergunta 4 — O que comprar hoje e por quê

**Recomendação: apartamento de 2 quartos no Centro.**

| Item | Valor |
|---|---|
| Preço de aquisição (mediana VivaReal) | **R$ 1.150.000** |
| Diária-base (alta temporada) | R$ 705 |
| Receita bruta anual projetada (base) | R$ 135.786 |
| Custos: 23% taxas + condomínio R$ 500/mês + IPTU R$ 1.725/ano | −R$ 38.956 |
| **Receita líquida anual (base)** | **R$ 96.830** (~R$ 8.070/mês) |
| **Payback** | **~11,9 anos** — faixa 11,1 (otimista) a 13,5 (conservador) |
| **Yield líquido** | **~8,4% a.a.** sobre o valor investido (11,8% bruto) |

**Por quê:**

- Melhor payback e melhor yield entre as 8 células confiáveis.
- Ticket de entrada acessível (~R$ 1,15 mi) frente ao 3q do Centro (R$ 2,1 mi) e ao 4q+ de Meia
  Praia (R$ 3,7 mi).
- Alta demanda relativa do Centro (fator 1,22, o maior de todos) e condomínio baixo (R$ 500),
  igual ao do Studio.
- 2 quartos absorvem tanto casal/família pequena quanto grupos — flexibilidade de ocupação.

**Alternativas:**

- **Menor capital:** `apartamento Studio/1q` — em **Meia Praia** (R$ 878 mil, payback ~13,1 anos)
  ou no **Centro** (R$ 890 mil, ~14,9 anos). O Studio tem a **maior taxa de reserva de curto
  prazo** observada (ocupação mediana de janeiro ~67% vs ~25–33% dos outros perfis), útil para
  quem prioriza liquidez de calendário.
- **Ticket baixo fora do eixo nobre:** `apartamento 2q em Morretes` (R$ 790 mil, ~14,7 anos).

**O que NÃO comprar como short stay:** 3 quartos (payback ~19–22 anos) e sobretudo **4+ quartos**
(37+ anos) — a matemática não fecha aos preços atuais de Itapema.

**Enquadramento honesto:** mesmo a melhor opção tem payback de ~12 anos e yield líquido de ~8%
a.a. Isso é coerente com um ativo imobiliário de renda em praça valorizada — o retorno vem da
combinação **fluxo de aluguel + valorização do imóvel** no longo prazo, não de payback rápido. E
todos os números dependem da ocupação de mercado assumida; no cenário conservador (alta 70% /
ombro 50% / baixa 40%) o payback do 2q no Centro sobe para ~13,5 anos.

---

## 7. Posição sobre a tese dos compactos no Centro

> **Tese da Seazone:** *"Apartamentos compactos (studio/1q) na região do Centro seriam a aposta
> mais eficiente."*

**A tese está direcionalmente correta, mas precisa de refinamento.**

A lógica de fundo — unidade compacta, ticket baixo, alta liquidez — se confirma: as **quatro
melhores combinações confiáveis** por payback são todas de 1–2 quartos (Centro 2q, Meia Praia
Studio/1q, Morretes 2q, Centro Studio/1q), e o `apartamento Studio/1q` tem a maior taxa de reserva
de curto prazo observada (ocupação mediana de janeiro **~67%** vs ~25% dos demais perfis) e o menor
ticket de entrada no Centro (mediana **R$ 890 mil**).

**Porém, restringir a recomendação a *Studio/1q no Centro* deixa retorno na mesa:** o
`apartamento 2q no Centro` paga-se em **~11,9 anos** (base) contra **~14,9** do Studio/1q — **25%
mais rápido** —, porque gera **quase o dobro da receita líquida** (R$ 96,8 mil vs R$ 59,7 mil/ano)
com **condomínio idêntico** (R$ 500/mês) e entrada só ~29% maior. Além disso, o Studio/1q rende
**melhor em Meia Praia** (~13,1 anos) do que no Centro.

**Recomendação:** manter a lógica da tese, mas **priorizar o 2 quartos no Centro** como aposta
principal e o **Studio/1q (Centro ou Meia Praia)** como opção de menor capital.

**Ressalva metodológica relevante:** a célula `Centro × Studio/1q` é **~78% da carteira de um único
`owner_id` — a própria Seazone**, concentrada em poucos prédios de estrutura completa. O teste da
tese é, portanto, **parcialmente auto-referente**: mede em boa parte o desempenho da carteira atual
da Seazone, não o mercado geral de studios do Centro. E o lado de venda dessa célula é fino (22
anúncios), o que torna a mediana de preço de entrada pouco robusta.

---

## 8. Limitações

- **Ocupação = referência, não medição.** Toda ocupação/`dias_reservados` observada cobre só a
  janela de scraping de 06–20/jan/2025. Março e abril praticamente não têm sinal utilizável.
- **Ocupação anual = premissa de mercado** (benchmarks ABIH-SC / temporada), não medida nos dados.
  O relatório roda 3 cenários exatamente por isso.
- **Amostras finas** em várias células: só 8 das 41 combinações `bairro × perfil` têm amostra
  sólida dos dois lados; o VivaReal de studios é pequeno (2% dos anúncios de venda).
- **Célula-foco da tese** ~78% de um único operador (Seazone) — teste parcialmente auto-referente.
- **Custos não modelados**: água/luz/internet, seguro, contador, ITBI/cartório/reforma na
  aquisição, vacância além da ocupação de mercado, IR sobre aluguel. O payback real tende a ser
  **maior** que o calculado.
- **`fator_demanda` e a curva de preço mensal** são premissas ancoradas em jan–abr e em
  benchmarks; a forma sazonal é a mesma para todas as células (só o nível varia).
- **Valorização do imóvel não está no cálculo** — só o fluxo de aluguel. Uma tese completa somaria
  a apreciação esperada do m² em Itapema.

---

## 9. Como reproduzir

Ver `README.md`. Em resumo: `python -m venv .venv`, `pip install -r requirements.txt`,
`python run_all.py`. Cada etapa grava um relatório em `outputs/reports/` e as tabelas em
`data/processed/`; os dashboards ficam em `dashboard/index.html`.
