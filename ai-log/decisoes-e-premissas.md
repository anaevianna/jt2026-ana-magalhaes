# Decisões e premissas — log dos checkpoints

Registro das decisões metodológicas tomadas com o usuário ao longo do desenvolvimento
(Claude Code). A regra de conduta do projeto foi: **parar e perguntar** antes de qualquer
manipulação de dados ou escolha de método; nada foi assumido sem aprovação explícita.

Convenções gerais aprovadas: stack Python 3.12; pipeline em scripts numerados + `run_all.py`;
dashboards como HTML estático (Plotly); código e saídas em português; star schema mantido (sem
tabelão); todo `*_id` como string; nenhum descarte silencioso de linhas.

---

## Ressalva permanente sobre ocupação (fixada após a Etapa 2, repetida em todos os relatórios)

A ocupação inferida do `Price_AV` (`ocupacao_inferida`, `ocupacao_liquida`, `dias_reservados`,
`proxy_receita_jf`) **é apenas referência comparativa**: mede só as reservas efetivadas na janela
de scraping de **06 a 20/jan/2025**, para datas já publicadas em 06/jan. A taxa de ocupação real
pode ser bem diferente. A ocupação usada no cálculo de retorno vem de **benchmarks de mercado** por
banda sazonal, com a ocupação observada entrando só como fator de demanda relativo entre
perfis/bairros.

---

## Checkpoint 1 — Limpeza (Etapa 1b)

Após a varredura de inconsistências (`outputs/reports/inconsistencias.md`):

- **Bairros (`suburb`)**: normalizar grafias (acentuação, caixa). `Taboleiro`/`Tabuleiro` →
  `Tabuleiro dos Oliveiras`. `Meia Praia - Frente Mar` e `Ocean Tower` → `Meia Praia`.
  `none` / vazio / `Lameiro` / `Itapema` → `Sem bairro` (manter, não dropar).
- **Bairros sem correspondência** entre Airbnb e venda: manter todos; o ROI só é calculável nos
  que existem nas duas bases (13 bairros).
- **Coordenadas**: `latitude`/`longitude` do `Details` são todas `0.0` → dropar; geolocalização
  vem só do `Mesh`.
- **`Details`**: dropar `min_nights` (100% zero). Criar flag `sem_avaliacao` (0 reviews e todos os
  ratings 0) e flag `ativo` (presente no `Price_AV`). Nenhuma linha removida. `check_in`/`check_out`
  ficam como estão. Booleanos vazios → mantidos como desconhecido (indiferente).
- **`Price_AV`**: manter o arquivo como está (só conversão de tipos); nenhuma linha removida,
  incluindo os 6 `listing_id` órfãos (sem match em Details/Mesh). Outliers de preço não aparados —
  tratados nas análises com mediana.
- **`VivaReal`**: remover duplicatas (linha inteira + por `listing_id`); manter só
  `listing_type ∈ {apartamento, casa}`. Outliers **não** aparados (usar mediana nas análises).
- **`Hosts`**: não excluir nenhuma linha (duplicatas de `owner_id` mantidas). Dropar
  `response_rate_shown` e `response_time_shown` (100% `<NA>`).

## Checkpoint 2 — Métricas base (Etapa 2)

- **Duas métricas de ocupação**: `ocupacao_inferida` (só sumiço de data) e `ocupacao_liquida`
  (sumiço − aparição de datas). Guardar as duas.
- **Janeiro à parte**: calcular, mas marcar `cobertura_parcial=True` (janela cobre só 21–31/jan);
  a métrica principal do período é **fev–abr**. A anualização não usa o jan observado como nível.
- **Mínimo |D1| ≥ 3** datas futuras observadas no mês para calcular ocupação de um listing-mês;
  abaixo disso a ocupação é NaN (a diária ainda é calculada).
- **Receita não entra na Etapa 2** — guardar só `dias_reservados` (contagem) e a diária,
  separados; a receita é montada na Etapa 3.

*Achado apresentado no checkpoint:* entre a 1ª e a última captura, ~4,4 mil datas sumiram mas ~8 mil
apareceram (o calendário se expandiu). Sinal aproveitável ≈ jan (parcial) + fev; mar/abr sem sinal.

## Checkpoint 3 — Anualização (Etapa 3)

- **Ocupação = mercado + fator relativo**: o nível vem de benchmarks por banda sazonal; os dados
  observados jan+fev entram **só** como `fator_demanda` por `bairro × perfil`. Nunca definem o
  nível absoluto.
- **3 cenários de ocupação de mercado** (alta / ombro / baixa): conservador **70 / 50 / 40**,
  base **80 / 55 / 45**, otimista **90 / 62 / 50** (%). Relatório destaca o Base; faixa
  conserv–otim = sensibilidade.
- **Diária = base observada + índice sazonal**: `diaria_base` por célula = mediana observada de
  **janeiro** (fallback fevereiro reescalada, depois período dessazonalizado). Índice mensal
  calibrado nos dados jan–abr (fev 0,94 · mar 0,82 · abr 0,69 vs jan) e extrapolado para mai–dez
  com desconto de baixa ~40% e leve alta em julho.
- **Sem fallback para célula pequena**: toda célula é projetada com a própria diária e o próprio
  fator de demanda, com qualquer n; cada linha carrega o n e um rótulo de confiança.
- Decisões travadas depois de ver os resultados: manter `share_4meses ≈ 0,53` (não ajustar a curva
  sazonal só pelo benchmark de Florianópolis); manter o piso do `fator_demanda` em 0,6.

## Checkpoint 4 — ROI / Payback (Etapa 4)

- **Taxas variáveis sobre a receita bruta = 23%**: 3% (taxa Airbnb do anfitrião) + 20% (gestão
  Seazone, já incluindo manutenção). Sem linha separada de manutenção.
- **`monthly_condo_fee`**: vazio ou `0` → não informado (fora da mediana); `0 < valor ≤ 10`
  (sentinelas) → substituído pela mediana dos valores reais (`> 10`) do mesmo `bairro × perfil`
  (fallback bairro → perfil → global); `> 10` → mantido.
- **`yearly_iptu`** não usado (esparso/ruidoso) → **IPTU = premissa fixa de 0,15% a.a. do preço de
  aquisição**.
- **`cleaning_fee`** = repasse ao hóspede → neutro (nem receita nem custo).
- **Preço de aquisição** = mediana de `sale_price` do VivaReal por célula, sem aparo de outliers.
- **Métrica de ranking = payback (meses)**, com yield líquido a.a. e, para comparação, yield bruto.
  Tudo nos 3 cenários.

## Checkpoint 5 — Características (Etapa 5)

- **Performance = proxy de receita jan+fev** por listing = `dias_reservados(jan+fev) ×
  diária_media(jan+fev)`. Só os 612 listings com sinal em jan ou fev.
- **Estratificado por perfil**: top/bottom 20% dentro de cada perfil, depois empilha (`casa*` num
  estrato único).
- **Bottom = todos os listings do estrato com 0 reservas detectadas** (grupos assimétricos,
  tamanhos reportados).
- **Regressão única, tudo junto**, com ressalva de causalidade reversa para ratings / nº de
  reviews / `sem_avaliacao`.
- Extensão pedida no checkpoint: análise de **amenidades** — 37 baldes canônicos por palavra-chave;
  comparar % top vs bottom por balde, com teste e correlação.

## Checkpoint 6 — Tese dos compactos (Etapa 6)

- **Sub-afirmação "compactos seguram melhor na baixa"**: não testável (janela de 14 dias). Em vez
  disso, destacar a **demanda de curto prazo** — Studio/1q tem a maior taxa de reserva de janeiro.
- **Referência ("vencedor") = `Centro × apartamento 2q`** (melhor payback entre as 8 confiáveis);
  mostrar também `Meia Praia × Studio/1q` como alternativa de entrada mais barata.
- **Saída**: relatório + `tese_compactos.parquet` + rascunho pronto da seção "Posição".

*Achado apresentado no checkpoint:* a célula `Centro × apartamento Studio/1q` é ~78% de um único
`owner_id` — a própria Seazone — em poucos prédios; o teste da tese é parcialmente auto-referente.

## Checkpoint 7 — Entregáveis (Etapa 7)

- Dashboards: **um `dashboard/index.html`** autocontido com as visualizações.
- `relatorio.md`: **narrativa completa** (4 perguntas + posição sobre a tese + metodologia +
  limitações).
- `ai-log/`: gerar este `decisoes-e-premissas.md`; o usuário adiciona depois os exports das demais
  conversas.
- **Sem PNGs** (só HTML; sem depender do kaleido).

### Ajuste pós-Etapa 7 — mapa geográfico

- Adicionada como **1ª visualização** do dashboard um **mapa OpenStreetMap** (sem token): 1 ponto
  por bairro, posicionado pela **média de lat/lon** dos anúncios daquele bairro (coordenadas do CSV
  bruto `Desafio/Bases/Mesh_Ids_Data_Itapema.csv`, com `suburb` normalizado). Cor = melhor yield
  líquido do bairro (cenário base, escala RdYlGn); tamanho do ponto ∝ nº de imóveis; hover com
  bairro, melhor perfil, yield, payback, nº de imóveis, amostra (confiável/indicativo) e nº de
  anúncios de venda. Centralizado em Itapema, zoom ~13.
- Detalhe técnico: o plotly 7.0 removeu `px.scatter_mapbox`; usado o sucessor direto
  `px.scatter_map` (MapLibre), que também usa tiles OpenStreetMap sem token.
- O `nº de anúncios de venda` e o rótulo `indicativo (n baixo)` entraram no hover porque em
  bairros com amostra fina (ex.: Alto São Bento, 1 anúncio de venda) o "melhor perfil" pode não
  representar o mercado; o hover deixa isso explícito.

### Ajuste 2 do mapa (a pedido)

- **Base do mapa em cinza claro**: `map_style` trocado de `open-street-map` para
  **`carto-positron`** (token-free), para os círculos de dados ganharem destaque.
- **Cor passou a ser o payback** (antes era o yield), com escala **forte e invertida**:
  **verde = payback menor (paga-se mais rápido)**, vermelho = payback maior. Escala custom
  `#1a9850 → #66bd63 → #d9ef8b → #fee08b → #fc8d59 → #d73027`. Marcadores com `opacity=0.92`.
  O yield continua no hover.

### Ajuste 3 do dashboard (a pedido)

- **Mapa de calor `bairro × perfil` removido** do dashboard (era o item 2) e das menções nos
  entregáveis (`README.md`, `CLAUDE.md`). Dashboard ficou com **5 figuras**, renumeradas.
- **Ranking de payback**: os rótulos (payback + yield) estavam sobre as barras de erro. Passaram
  a ser um trace de texto próprio, ancorado **à direita do whisker do cenário conservador**
  (offset pequeno), com margem direita reservada e `cliponaxis=False` — sem sobreposição.
- **"O que separa top de bottom performers"**: todos os rótulos de eixo traduzidos para português
  legível, sem underscores (dicionário `ROTULOS` + fallback `replace("_"," ").capitalize()`).
  Ex.: `number_of_reviews_host` → "Nº de avaliações do anfitrião", `is_professional` → "Anfitrião
  profissional", `sala_jogos` → "Sala de jogos", `detector_fumaca` → "Detector de fumaça". Para os
  rótulos longos não colidirem, os 2 subgráficos passaram de lado a lado para **empilhados**
  (largura total cada), com `automargin` nos eixos y.

### Ajuste 4 do dashboard (a pedido)

- **Nova ordem das figuras**: 1 Mapa geográfico · 2 Sazonalidade · 3 Ranking de payback ·
  4 O que separa top de bottom · 5 Tese dos compactos.
- O **texto de AVISO sobre ocupação** saiu do topo do documento e passou a aparecer **junto ao
  gráfico de sazonalidade** (logo abaixo da legenda dele), que é onde o dado observado
  jan–abr aparece.

### Ajuste 5 do dashboard — "6. Indicação de compra" (a pedido)

- Nova **6ª seção** com **8 cards** de imóveis reais do VivaReal (`data/interim/vivareal.parquet`,
  campo de link = `link_url`). Não é gráfico Plotly, é HTML/CSS.
- **Seleção**: ranking de payback das células **confiáveis**. As 2 primeiras (`Centro · apto 2q`,
  `Meia Praia · apto Studio/1q`) → tag **"Top retorno"**; a 3ª e 4ª (`Morretes · apto 2q`,
  `Centro · apto Studio/1q`) → tag **"Alternativa"**. De cada célula, os **2 imóveis mais baratos**
  (`sale_price`). Ordem: 4 "Top retorno", depois 4 "Alternativa".
- **Decisão do usuário — "melhor preço" = menor `sale_price` absoluto**, após: filtro de sanidade
  (`usable_area ≥` piso por faixa — Studio/1q 25 m² · 2q 40 m²; `2500 ≤ R$/m² ≤ 18000`, que
  descarta studios de 15–21 m² e erros) + dedup por `link_url` e por chave de conteúdo
  (preço arredondado ao milhar, área, quartos, banheiros, vagas).
- **Decisão do usuário — payback no card = o da célula** (`payback_anos_base`, cenário base),
  igual para os 2 cards da mesma célula. Não é payback do imóvel específico.
- Card mostra: bairro + perfil, preço, área útil, quartos/banheiros/vagas, condomínio (só se
  `monthly_condo_fee > 10`, senão "não informado"), payback da célula, `n_air`/`n_venda` da
  célula (consistência com o aviso de confiança do resto do dashboard) e link para o anúncio.
- Ressalva no texto da seção: bairro = classificação `suburb` do VivaReal; link leva ao anúncio
  original (preço/disponibilidade podem ter mudado); "não é recomendação de investimento".
