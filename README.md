[🎥 Vídeo da apresentação](https://drive.google.com/file/d/1HETi5PHd6nenkj8vUlX-6QdXONIyS4dv/view?usp=sharing)

[📊 Dashboard interativo](https://anaevianna.github.io/jt2026-ana-magalhaes/dashboard/index.html)
(via GitHub Pages) — ou abra `dashboard/index.html` do repositório localmente no navegador.

# Análise de investimento short stay — Itapema (SC)

Hackathon Jovens Talentos AI Builder 2026 (Seazone). A partir de anúncios de Airbnb e de venda
(VivaReal) de Itapema, o projeto identifica a combinação **perfil de imóvel × bairro** que
maximiza o retorno de uma operação de short stay, entrega o cálculo de **payback / yield** em
3 cenários e toma uma posição sobre a tese interna de que "compactos no Centro" seriam a aposta
mais eficiente.

**Recomendação (resumo):** comprar **apartamento de 2 quartos no Centro** (payback ~11,9 anos,
yield líquido ~8,4% a.a.); Studio/1q no Centro ou em Meia Praia como opção de menor capital.
Detalhes e ressalvas em [`relatorio.md`](relatorio.md).

> ⚠️ **Sobre ocupação:** os dados de disponibilidade são 3 capturas de calendário de janeiro/2025.
> A "ocupação inferida" mede só reservas feitas na janela de ~14 dias de scraping — **não é a taxa
> real**. A ocupação usada no payback vem de benchmarks de mercado por banda sazonal, não dos
> dados. Ver a seção "Ressalva central sobre ocupação" no relatório.

## Como rodar

Requisito: **Python 3.12**.

```bash
python -m venv .venv
# Windows:        .venv\Scripts\activate
# Linux/macOS:    source .venv/bin/activate
pip install -r requirements.txt

python run_all.py            # roda as 7 etapas em ordem
python run_all.py --ate 4    # para depois da etapa indicada (1a, 1b, 2, 3, 4, 5, 6, 7)
```

Cada script também roda isolado: `python src/03_metricas_base.py` etc. A pipeline é idempotente —
cada etapa lê o parquet da etapa anterior e regrava suas saídas.

## Estrutura

```
Desafio/Bases/*.csv        dados brutos (somente leitura — nunca sobrescritos)
Desafio/Planejamento/      contexto e plano de análise originais
src/                       bases.py, comum.py + scripts numerados 01..08
run_all.py                 orquestrador (--ate <etapa>)
data/interim/*.parquet     bases limpas (Etapa 1b)          [git-ignored]
data/processed/*.parquet   tabelas de métricas e resultados  [git-ignored]
outputs/reports/*.md       um relatório por etapa (auditoria da análise)
dashboard/index.html       5 gráficos + seção de indicação de compra (abre offline)
relatorio.md               recomendação final + posição sobre a tese
ai-log/                     registro das conversas com IA
```

Fluxo: `Desafio/Bases/` → `data/interim/` → `data/processed/` → `outputs/reports/` +
`dashboard/index.html` + `relatorio.md`.

## Etapas da pipeline

| Etapa | Script | Saída principal |
|---|---|---|
| 1a — Descoberta | `01_descoberta.py` | `outputs/reports/inconsistencias.md` |
| 1b — Limpeza | `02_limpeza.py` | `data/interim/*.parquet` |
| 2 — Métricas base | `03_metricas_base.py` | diária, ocupação inferida, dias reservados por `bairro × perfil × mês` |
| 3 — Anualização | `04_anualizacao.py` | receita bruta projetada 12 meses (3 cenários) |
| 4 — ROI / Payback | `05_roi_payback.py` | `roi_bairro_perfil.parquet` |
| 5 — Características | `06_caracteristicas.py` | top vs bottom performers, regressão, amenidades |
| 6 — Tese dos compactos | `07_tese_compactos.py` | `tese_compactos.parquet` + posição |
| 7 — Entregáveis | `08_dashboards.py` | `dashboard/index.html` |

## Entregáveis

- **[`relatorio.md`](relatorio.md)** — recomendação final, respostas às 4 perguntas do desafio,
  posição sobre a tese, limitações.
- **`dashboard/index.html`** — mapa geográfico dos bairros, sazonalidade, ranking de payback,
  características top/bottom, tese dos compactos e **indicação de compra** (8 imóveis reais do
  VivaReal). Arquivo único, abre no navegador sem internet.
- **`outputs/reports/`** — trilha de auditoria: um relatório por etapa, com as premissas e os
  avisos metodológicos.
- **`ai-log/`** — decisões e premissas acordadas ao longo da análise.

## Stack

Python 3.12 · pandas · numpy · pyarrow · plotly · scikit-learn · statsmodels. Sem serviços
externos; tudo roda local.
