# Plano de Análise — Hackathon Jovens Talentos AI Builder 2026

## Objetivo Central

Identificar a combinação **perfil de imóvel × localização** que maximiza o ROI (receita estimada ÷ preço de aquisição), usando a receita do período observado como base comparativa entre perfis, validação cruzada por reviews, e uma estimativa anualizada com premissas sazonais explícitas para o cálculo final de retorno. A análise de características e localizações serve para qualificar a recomendação e orientar a operação.

## Regra Geral de Execução

**Em qualquer etapa**, se o Code identificar inconsistências, conflitos nos dados, resultados inesperados ou decisões ambíguas: **parar e perguntar antes de seguir.** Não assumir, não corrigir silenciosamente, não prosseguir com premissas próprias. Toda manipulação, tratamento ou decisão sobre os dados precisa de aprovação explícita.

---

## Perguntas do Desafio

1. **Melhor perfil de imóvel** (tipologia + nº quartos + tipo anúncio) — análise geral e por bairro
2. **Melhor localização em receita** — setorizar por área
3. **Características que explicam melhores receitas** — atributos comuns dos top e bottom performers
4. **O que comprar hoje e por quê** — estimativa de retorno + payback + posição sobre a tese (compactos no Centro)

---

## Estrutura dos Dados (Star Schema)

```
                    ┌──────────────────┐
                    │  Hosts_ids       │
                    │  (dim anfitrião) │
                    └────────┬─────────┘
                             │ owner_id
                             │
┌──────────────┐    ┌────────┴─────────┐    ┌──────────────────┐
│ Mesh_Ids     │────│  Details         │    │  Price_AV        │
│ (dim local)  │    │  (fato listings) │────│  (fato preços)   │
└──────────────┘    └──────────────────┘    └──────────────────┘
  airbnb_listing_id   airbnb_listing_id      airbnb_listing_id

┌──────────────────┐
│  VivaReal        │
│  (fato vendas)   │  ← sem chave direta; cruza por bairro + perfil
└──────────────────┘
```

**Não unificar em tabelão.** Joins sob demanda conforme a análise.

---

## ETAPA 1 — Limpeza e Preparação

### Abordagem: descoberta primeiro, ação depois

**NÃO aplicar limpezas predefinidas.** O Code deve:
1. Carregar cada CSV e fazer uma **varredura de inconsistências** (valores únicos de campos categóricos, distribuições, nulos, outliers, formatos de data, tipos de dados)
2. **Apresentar um relatório de inconsistências** encontradas por base
3. **Pedir aprovação** antes de cada manipulação

Isso garante que nada seja cortado ou transformado sem validação.

### Para cada base, o Code deve levantar:
- Valores únicos de campos categóricos (listar todos — ex: todas as grafias de bairros)
- Distribuição de campos numéricos (min, max, média, mediana, percentis, outliers)
- Nulos, vazios, `<NA>`, zeros suspeitos (ex: ratings = 0 significam "sem avaliação"?)
- Tipos de dados (datas como string, numéricos como texto, etc.)
- Duplicatas (linhas inteiras ou por chave)
- Inconsistências entre bases (ex: nomes de bairros no Mesh vs VivaReal)

### Orientações específicas por base:

**Details_Itapema.csv** — tabela fato principal
- Criar campo **"perfil"** após limpeza: combinação de `listing_type` + faixa de quartos (Studio/1q, 2q, 3q, 4q+)
- A separação entre listings "ativos" (com dados no Price) e "inativos" será feita como flag, não como exclusão — para manter flexibilidade

**Mesh_Ids_Data_Itapema.csv** — dimensão localização
- Atenção especial aos nomes de bairros: há variações de grafia (ex: "Meia Praia" em múltiplas formas). Listar TODOS os valores únicos de `suburb` e cruzar com os do VivaReal

**Hosts_ids_Itapema.csv** — dimensão anfitrião
- Prioridade baixa. Pode ser usada pontualmente (ex: superhost na etapa 5), mas não é central para a análise. Limpar o básico.
- `years_host` / `months_host` = tempo do HOST na plataforma, NÃO do anúncio

**Price_AV_Itapema.csv** — fato preços/disponibilidade
- Base de snapshots de disponibilidade (3 capturas: 6/jan, 7/jan, 20/jan)
- **NÃO deduplicar por padrão** — múltiplas capturas por listing+date são necessárias para inferir ocupação
- Tratamento de capturas será feito na hora da consulta, conforme a análise:
  - Diária média → usar captura mais recente por listing+date
  - Ocupação inferida → usar TODAS as capturas (datas que somem = reservadas)

**VivaReal_Itapema.csv** — fato mercado de compra
- Normalizar bairros para bater com Mesh
- Criar mesmo campo **"perfil"** para permitir cruzamento com dados Airbnb

---

## ETAPA 2 — Métricas Base (Receita do Período Observado)

**Granularidade: bairro × perfil × mês** (jan, fev, mar, abr)

### Métricas por célula:

1. **Diária mediana** — preço mediano das datas disponíveis (usar 1 captura por listing+date, a mais recente)

2. **Ocupação inferida** — % de datas que sumiram entre capturas (para listings com 2+ capturas)
   - Comparar datas futuras (em relação à última captura) entre primeira e última captura
   - Data sumiu = foi reservada (proxy)

3. **Receita do período por listing** — dias reservados (inferidos) × preço médio das diárias do listing

4. **Receita mediana por bairro × perfil × mês** — métrica comparativa central

### Atenção à amostra:
- ~1.000 listings × ~4 perfis × ~5 bairros × 4 meses = muitas células pequenas
- Sinalizar quando n < 10 listings na célula
- Manter também visão **agregada do período** (4 meses) para comparações com amostra maior

---

## ETAPA 3 — Estimativa Anualizada (Premissas Sazonais)

### Faixas sazonais (com fontes):

| Faixa | Meses | Ocupação referência | Fonte |
|-------|-------|-------------------|-------|
| **Alta** | Dez–Fev | 70-95% | ABIH-SC: 72% média hoteleira, picos de 95%. Dados de aluguel por temporada: 92-97% |
| **Ombro** | Mar, Nov | Transição | Dados observados: Mar = 7.6% (nos nossos dados), porém é transição pós-pico |
| **Baixa** | Abr–Out | 40-50% | ABIH-SC/Secretaria de Turismo: 45% na baixa (mai-ago) |

**Fontes citáveis:**
- Secretaria de Turismo de Itapema + ABIH-SC (via reportagens 2026)
- Blog Lançamentos Itapema (dados de ocupação por temporada)
- Referência Capital (benchmark de retorno em SC: até 1,4% a.m. no Airbnb)
- Anfitriões de Aluguel (Florianópolis como mercado análogo: ~70% da receita anual em 4 meses)

### Método:
1. Extrair coeficientes de preço e ocupação dos dados observados (jan-abr)
2. Aplicar benchmarks de mercado para os meses faltantes (mai-dez)
3. Projetar receita mensal para os 12 meses
4. Somar = receita anual estimada por perfil × bairro
5. **Documentar TODAS as premissas explicitamente no relatório**

### Observação importante:
- Os dados observados mostram ocupação baixa (3-43%) porque o scraping captura disponibilidade, não reservas confirmadas
- Os benchmarks de mercado (ABIH, Secretaria) medem ocupação hoteleira/real, que tende a ser maior
- Reconhecer essa diferença metodológica no relatório

---

## ETAPA 4 — ROI e Payback (Pergunta 4)

### Receita líquida anual = Receita bruta - Custos

**Custos mensais fixos (por perfil × bairro):**
- **Condomínio**: extrair do VivaReal (mediana por perfil × bairro) — disponível para ~5.800 anúncios
- **IPTU**: poucos dados na base; usar premissa por faixa de valor do imóvel
- **Manutenção**: premissa de 5-10% da receita bruta

**Custos variáveis:**
- **Taxa plataforma (Airbnb)**: ~3% hóspede + ~14-16% anfitrião ≈ simplificar para 20% sobre receita
- **Taxa Seazone (gestão)**: benchmark 15-30% da receita (usar 20% como premissa base)
- **Limpeza**: `cleaning_fee` dos dados — pode ser receita (repassada ao hóspede) ou custo; definir tratamento

### Payback:
```
Payback (meses) = Preço de compra (VivaReal) ÷ Receita líquida mensal média
```

**Preço de compra**: mediana do VivaReal por perfil × bairro

**Ponto importante**: bairros com condomínio alto (ex: Meia Praia com prédios novos) podem ter ROI pior que bairros mais simples com custos menores — isso pode inverter rankings baseados só em receita bruta.

---

## ETAPA 5 — Análise de Características (Pergunta 3)

### Top vs Bottom performers:
- Separar **top 20%** e **bottom 20%** por receita do período
- Comparar atributos entre os grupos:
  - `is_superhost`
  - `can_instant_book`
  - `is_guest_favorite`
  - `star_rating` (filtrar > 0)
  - `location_rating` — qualifica localização dentro do bairro
  - `value_rating` — percepção de custo-benefício
  - `cleanliness_rating` — relevante para operação Seazone
  - `picture_count`
  - Número de amenidades (contar itens da lista)

### Correlações:
- Correlação simples entre receita e variáveis numéricas
- Se viável no tempo: regressão rápida para identificar variáveis de maior peso

### Ratings — cuidados:
- Filtrar ratings > 0 (muitos sem avaliação)
- `location_rating` é especialmente útil: nota do hóspede sobre localização, complementa análise por bairro

---

## ETAPA 6 — Posição sobre a Tese

**Tese interna da Seazone:** "Apartamentos compactos (studio/1q) na região do Centro seriam a aposta mais eficiente."

### Testar com os dados:
- Onde o perfil **apartamento studio/1q × Centro** aparece no ranking de ROI/payback?
- Comparar com o perfil vencedor da análise
- Considerar:
  - Amostra: studio/1q é 14% do Airbnb e 5% do VivaReal — sinalizar se a amostra é pequena demais
  - Preço de entrada mais baixo (vantagem no payback)
  - Ocupação: compactos seguram melhor na baixa temporada?
  - Custo operacional menor (condomínio, limpeza, manutenção)

### Posição: defender ou refutar com números.

---

## ETAPA 7 — Relatório Final e Dashboards

### Visualizações que embasam a recomendação:

1. **Mapa de calor de receita mediana por bairro** — com filtro por mês (jan, fev, mar, abr) + consolidado do período

2. **Comparativo de ROI/payback por perfil × bairro** — tabela ou gráfico de barras

3. **Sazonalidade: preço + ocupação por mês** — gráfico de duas escalas (diária mediana R$ + ocupação %)
   - Pode ser cortado por perfil ou bairro para mostrar quem "segura" melhor na baixa

4. **Top/bottom performers e suas características** — comparativo visual dos atributos

5. **Tabela decisória final** — ranking com a recomendação e posição sobre a tese

### Entregáveis:
- `README.md` — como rodar + link do vídeo (primeira linha)
- `relatorio.md` — recomendação final escrita + posição sobre a tese
- `ai-log/` — exportar conversas (este chat + sessões do Code) em .md/.txt/.json
- Código reproduzível com instruções claras

---

## Ordem de Execução no Code

```
1. Carregar e limpar os 5 CSVs (Etapa 1)
2. Calcular métricas base por bairro × perfil × mês (Etapa 2)
3. Estimar receita anualizada com premissas sazonais (Etapa 3)
4. Cruzar com VivaReal e calcular ROI/payback (Etapa 4)
5. Análise de características dos top/bottom performers (Etapa 5)
6. Testar a tese dos compactos no Centro (Etapa 6)
7. Gerar dashboards e relatório final (Etapa 7)
```

Cada etapa deve ser validada antes de seguir para a próxima.
