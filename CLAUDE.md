# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Hackathon Jovens Talentos AI Builder 2026 (Seazone). Goal: analyze the Itapema/SC real-estate
market — Airbnb listings + VivaReal sale listings — and deliver a **short-stay investment
recommendation**. The central question is the **property profile × location** combination that
maximizes ROI (estimated revenue ÷ acquisition price).

**This is a data-analysis project, not an application.**

Stack: **Python 3.12** in `.venv/`. Deps in `requirements.txt` (pandas, numpy, pyarrow, plotly,
scikit-learn, statsmodels, tabulate). Pipeline is **numbered scripts in `src/`** orchestrated by
`run_all.py` (`python run_all.py` runs all 7 stages; `--ate <etapa>` stops early — 1a/1b/2..7).
Each stage reads the previous stage's parquet, writes its own tables to `data/processed/` and a
report to `outputs/reports/`.

```
.venv/Scripts/python.exe run_all.py             # full pipeline
.venv/Scripts/python.exe run_all.py --ate 4     # stop after a stage
.venv/Scripts/python.exe src/06_caracteristicas.py   # any stage runs standalone
```

**All 7 stages complete.** Deliverables at repo root: [relatorio.md](relatorio.md) (final
recommendation + thesis position + limitations), `dashboard/index.html` (5 Plotly figures — incl.
a light-gray geographic map of the bairros via `px.scatter_map` + `carto-positron`, coloured by
payback — plus an "Indicação de compra" section of 8 real VivaReal listing cards; one
self-contained file),
`outputs/reports/*.md` (one per stage — audit trail), `ai-log/` (decision
log; user adds raw conversation exports). `README.md` line 1 has a video-link placeholder to fill.
`git init` done; nothing committed yet (user's call).

Headline result: buy **2-bedroom apartment in Centro** (payback ~11.9 yrs base, net yield ~8.4%);
Studio/1q (Centro or Meia Praia) as lower-ticket option. Thesis "compact studio/1q in Centro":
directionally right, needs refinement (2q wins), and the `Centro × Studio/1q` cell is ~78% one
owner (Seazone) so the test is partly self-referential.

Stage → script map: 1a `01_descoberta` · 1b `02_limpeza` · 2 `03_metricas_base` · 3 `04_anualizacao`
· 4 `05_roi_payback` · 5 `06_caracteristicas` · 6 `07_tese_compactos` · 7 `08_dashboards`.
Shared helpers: `src/bases.py` (`carregar_bruto`, `carregar_interim`), `src/comum.py` (suburb map,
perfil bands, type converters, `contar_lista_json`).

**Permanent caveat (repeat in every report + final `relatorio.md`):** inferred occupancy
(`ocupacao_inferida`, `ocupacao_liquida`, `dias_reservados`) is **reference only** — it measures
just the bookings *made within the 06–20 Jan 2025 scraping window*, for dates already on the
calendar on 06 Jan. Real occupancy can differ substantially (higher or lower). Never read these as
the property's monthly/annual occupancy. The snapshots span only ~14 days, so the proxy
structurally understates occupancy the further out the month — Jan/Feb carry usable comparative
signal, Mar/Apr are mostly calendar expansion; `ocupacao_liquida` is meaningful only for Jan/Feb.
Occupancy for the return calc (Etapa 3+) comes from market benchmarks (`PREMISSAS_OCUPACAO`,
3 scenarios; `INDICE_PRECO` monthly price curve), anchored to the observed signal only via a
per-cell `fator_demanda` (clip 0.6–1.4). Cost model (Etapa 4): variable take 23% (3% platform +
20% Seazone incl. maintenance); IPTU 0.15%/yr of price; `monthly_condo_fee` ≤0/empty = missing,
0<x≤10 imputed to the `suburb×perfil` median of real values (>10); `cleaning_fee` = pass-through.
Per-stage method + assumptions are documented in each `outputs/reports/*.md`.

## Working rule (from the user, non-negotiable)

At **every step**, if you find data inconsistencies, conflicts, unexpected results, or ambiguous
decisions: **stop and ask before proceeding.** Do not assume, do not silently fix, do not proceed
on your own premises. Every data cleaning, transformation, or modeling decision needs the user's
explicit approval. Planning and instructions are in Portuguese; the deliverables are in Portuguese.

Etapa 1 specifically requires **discovery before action**: load each CSV, produce an inconsistency
report (unique categorical values, distributions, nulls, outliers, dtypes, duplicates,
cross-base mismatches), then request approval before any manipulation.

## Data — `Desafio/Bases/` (star schema, join on demand — do NOT flatten into one table)

| File | Role | Key |
|---|---|---|
| `Details_Itapema.csv` | fact — ~4,441 Airbnb listings (type, bedrooms, ratings, amenities, `cleaning_fee`, `owner_id`) | `airbnb_listing_id` |
| `Mesh_Ids_Data_Itapema.csv` | dim — location (lat/long, `suburb`) | `airbnb_listing_id` |
| `Hosts_ids_Itapema.csv` | dim — host (superhost, tenure, response rate). Low priority | `owner_id` |
| `Price_AV_Itapema.csv` | fact — ~118k availability snapshots, price per date. 3 captures (Jan 6, 7, 20 2025). Dates disappearing between captures = booking proxy | `airbnb_listing_id` |
| `VivaReal_Itapema.csv` | fact — sale listings (`sale_price`, `usable_area`, `monthly_condo_fee`, `suburb`). No direct key to Airbnb — cross by suburb + profile | — |

Data notes that drive the analysis:
- **Do not deduplicate `Price_AV`** — multiple captures per listing+date are needed to infer occupancy.
  Median daily rate → use most recent capture per listing+date; inferred occupancy → use all captures.
- `suburb` has spelling variants (e.g. "Meia Praia"); list all unique values in `Mesh` and reconcile with `VivaReal`.
- Ratings of `0` mean "no review" — filter `> 0` before using them. `<NA>` appears as a literal string.
- `years_host` / `months_host` = host tenure on the platform, **not** the listing's age.
- Build a `perfil` field on both `Details` and `VivaReal`: `listing_type` + bedroom band (Studio/1q, 2q, 3q, 4q+).
- Active vs inactive listings (present in `Price_AV` or not) → a flag, never a row exclusion.

## Analysis pipeline (see `Desafio/Planejamento/plano-analise-hackathon.md` for full detail)

1. Load + clean the 5 CSVs (discovery report → approval per change)
2. Base metrics per **suburb × perfil × month** (Jan–Apr): median daily rate, inferred occupancy, period revenue; flag cells with n < 10
3. Annualized revenue with **explicit, sourced seasonality assumptions** (high Dec–Feb, shoulder Mar/Nov, low Apr–Oct) — document every premise in the report
4. Cross with `VivaReal` for ROI + payback = sale price ÷ net monthly revenue; account for condo fees inverting gross-revenue rankings
5. Characteristics of top-20% vs bottom-20% performers (superhost, instant book, guest favorite, ratings > 0, picture count, amenity count; correlations)
6. Test the internal thesis: "compact units (studio/1q) in Centro are the most efficient bet" — defend or refute with numbers
7. Final report + dashboards

## Deliverables (at repo root)

- `README.md` — video link on the first line, then how to run
- `relatorio.md` — final recommendation + position on the compact-units-in-Centro thesis
- `ai-log/` — exported AI conversations (`.md` / `.txt` / `.json`)
- Reproducible code + dashboards/visualizations backing the recommendation
