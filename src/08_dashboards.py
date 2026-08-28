"""Etapa 7 -- Dashboards.

Gera um unico HTML autocontido `dashboard/index.html` (Plotly embutido, abre
offline) com 5 visualizacoes + uma secao de indicacao de compra (8 cards de
imoveis do VivaReal). So le `data/processed/*`, `data/interim/vivareal.parquet`
e as coordenadas de `Desafio/Bases/Mesh_Ids_Data_Itapema.csv`; nao recalcula
metricas.

>>> A ocupacao inferida da Etapa 2 e APENAS REFERENCIA COMPARATIVA (reservas
    feitas entre 06 e 20/jan/2025). A taxa real pode ser bem diferente. <<<
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from bases import carregar_bruto
from comum import normalizar_suburb

RAIZ = Path(__file__).resolve().parent.parent
DIR_PROC = RAIZ / "data" / "processed"
DIR_INTERIM = RAIZ / "data" / "interim"
SAIDA = RAIZ / "dashboard" / "index.html"

MES_NOME = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
COR_FOCO = "#d1495b"
COR_PAD = "#3a6ea5"
AREA_MIN_FAIXA = {"Studio/1q": 25, "2q": 40, "3q": 55, "4q+": 70}


def brl(x) -> str:
    return "n/d" if pd.isna(x) else "R$ " + f"{x:,.0f}".replace(",", ".")

# Rotulos legiveis em portugues para os eixos do grafico de caracteristicas.
ROTULOS = {
    # atributos (caracteristicas_top_bottom)
    "is_superhost": "Superhost",
    "can_instant_book": "Reserva imediata",
    "is_guest_favorite": "Favorito dos hóspedes",
    "is_professional": "Anfitrião profissional",
    "is_new_listing": "Anúncio novo",
    "sem_avaliacao": "Sem avaliação",
    "picture_count": "Qtd. de fotos",
    "n_amenidades": "Qtd. de amenidades",
    "number_of_reviews": "Nº de avaliações",
    "number_of_bathrooms": "Nº de banheiros",
    "number_of_beds": "Nº de camas",
    "number_of_guests": "Nº de hóspedes",
    "cleaning_fee": "Taxa de limpeza",
    "star_rating_host": "Nota do anfitrião",
    "years_host": "Anos como anfitrião",
    "months_host": "Meses como anfitrião",
    "number_of_reviews_host": "Nº de avaliações do anfitrião",
    "star_rating": "Nota geral",
    "guest_satisfaction_overall": "Satisfação dos hóspedes",
    "location_rating": "Nota de localização",
    "value_rating": "Nota de custo-benefício",
    "cleanliness_rating": "Nota de limpeza",
    "accuracy_rating": "Nota de precisão do anúncio",
    "checkin_rating": "Nota de check-in",
    "communication_rating": "Nota de comunicação",
    # amenidades (caracteristicas_amenidades / MAPA_AMENIDADES)
    "wifi": "Wi-Fi",
    "ar_condicionado": "Ar-condicionado",
    "aquecimento": "Aquecimento",
    "cozinha": "Cozinha",
    "microondas": "Micro-ondas",
    "forno": "Forno",
    "fogao": "Fogão",
    "geladeira": "Geladeira",
    "freezer": "Freezer",
    "frigobar": "Frigobar",
    "cafeteira": "Cafeteira",
    "loucas_utensilios": "Louças e utensílios",
    "maquina_lavar": "Máquina de lavar",
    "secadora": "Secadora",
    "ferro_passar": "Ferro de passar",
    "secador_cabelo": "Secador de cabelo",
    "roupa_cama_extra": "Roupa de cama extra",
    "tv": "TV",
    "espaco_trabalho": "Espaço de trabalho",
    "self_checkin": "Check-in autônomo",
    "entrada_privada": "Entrada privada",
    "elevador": "Elevador",
    "estacionamento": "Estacionamento",
    "piscina": "Piscina",
    "churrasqueira": "Churrasqueira",
    "academia": "Academia",
    "sauna": "Sauna",
    "sala_jogos": "Sala de jogos",
    "vista_mar": "Vista para o mar",
    "acesso_praia": "Acesso à praia",
    "varanda_patio": "Varanda / pátio",
    "pet_friendly": "Aceita animais",
    "cameras_seguranca": "Câmeras de segurança",
    "detector_fumaca": "Detector de fumaça",
    "extintor": "Extintor de incêndio",
    "familia_bebe": "Itens para bebê / família",
    "estadia_longa": "Estadias longas",
}


def rotulo(s: str) -> str:
    return ROTULOS.get(s, s.replace("_", " ").capitalize())

AVISO = (
    "<b>AVISO — a ocupacao inferida e apenas referencia.</b> "
    "As metricas de demanda observada (`dias_reservados`, ocupacao de jan/fev) medem so as "
    "reservas feitas na janela de scraping de 06 a 20/jan/2025; a taxa real pode ser bem "
    "diferente. A ocupacao usada no payback/yield vem de <b>benchmarks de mercado</b> por banda "
    "sazonal (3 cenarios), nao de medicao."
)


def carregar():
    return {p.stem: pd.read_parquet(p) for p in DIR_PROC.glob("*.parquet")}


# --------------------------------------------------------------------------- #
def fig_mapa(roi: pd.DataFrame):
    """Mapa (base cinza claro): 1 ponto por bairro (media de lat/lon dos imoveis),
    cor = payback do melhor perfil (verde = mais rapido), tamanho = nº de imoveis.
    Coordenadas do CSV bruto do Mesh."""
    # escala forte, verde (payback baixo) -> vermelho (payback alto)
    ESCALA_PAYBACK = [
        [0.00, "#1a9850"], [0.20, "#66bd63"], [0.40, "#d9ef8b"],
        [0.55, "#fee08b"], [0.75, "#fc8d59"], [1.00, "#d73027"],
    ]
    mesh = carregar_bruto()["mesh"][["airbnb_listing_id", "latitude", "longitude", "suburb"]].copy()
    mesh["lat"] = pd.to_numeric(mesh["latitude"], errors="coerce")
    mesh["lon"] = pd.to_numeric(mesh["longitude"], errors="coerce")
    mesh = mesh[mesh["lat"].between(-27.35, -26.90) & mesh["lon"].between(-48.85, -48.40)]
    mesh["suburb"], _ = normalizar_suburb(mesh["suburb"])
    geo = mesh.groupby("suburb").agg(
        lat=("lat", "mean"), lon=("lon", "mean"), n_imoveis=("airbnb_listing_id", "nunique")
    ).reset_index()

    idx = roi.groupby("suburb")["yield_liquido_base"].idxmax()
    best = (roi.loc[idx, ["suburb", "perfil", "yield_liquido_base", "payback_anos_base",
                          "n_viva", "confiavel"]]
            .rename(columns={"perfil": "melhor_perfil",
                             "yield_liquido_base": "best_yield",
                             "payback_anos_base": "payback_anos"}))
    m = geo.merge(best, on="suburb", how="inner")
    m = m[m["suburb"] != "Sem bairro"].copy()
    m["yield_pct"] = (m["best_yield"] * 100).round(1)
    m["payback_anos"] = m["payback_anos"].round(1)
    m["amostra"] = np.where(m["confiavel"], "confiavel", "indicativo (n baixo)")

    # plotly 7 removeu px.scatter_mapbox; scatter_map (MapLibre) e o sucessor direto,
    # tambem com tiles OpenStreetMap e sem token.
    fig = px.scatter_map(
        m, lat="lat", lon="lon", color="payback_anos", size="n_imoveis",
        color_continuous_scale=ESCALA_PAYBACK, size_max=40, zoom=13,
        center={"lat": float(m["lat"].mean()), "lon": float(m["lon"].mean())},
        hover_name="suburb",
        hover_data={"melhor_perfil": True, "payback_anos": ":.1f", "yield_pct": ":.1f",
                    "n_imoveis": True, "amostra": True, "n_viva": True,
                    "lat": False, "lon": False},
    )
    fig.update_traces(
        marker={"opacity": 0.92},
        hovertemplate=(
            "<b>%{hovertext}</b><br>melhor perfil: %{customdata[0]}<br>"
            "payback: %{customdata[1]:.1f} anos<br>yield líq.: %{customdata[2]:.1f}%<br>"
            "nº imóveis (Airbnb): %{customdata[3]}<br>"
            "amostra: %{customdata[4]} · anúncios de venda: %{customdata[5]}<extra></extra>"))
    fig.update_layout(map_style="carto-positron", height=540,
                      margin=dict(t=10, b=10, l=0, r=0),
                      coloraxis_colorbar=dict(title="payback<br>(anos)"))
    cap = ("Cada ponto e um bairro, posicionado pela media de lat/lon dos anuncios de Airbnb "
           "(coordenadas de `Desafio/Bases/Mesh_Ids_Data_Itapema.csv`). Cor = payback (anos) do "
           "melhor perfil do bairro (cenario base): <b>verde = paga-se mais rapido</b>, vermelho "
           "= mais lento. Tamanho = nº de "
           "imoveis mapeados. So bairros com anuncio de Airbnb e de venda.")
    return "1. Mapa geografico — retorno por bairro em Itapema", cap, fig


def fig_ranking(roi: pd.DataFrame):
    c = roi[roi["confiavel"]].sort_values("payback_anos_base", ascending=False).copy()
    c["cell"] = c["suburb"] + " · " + c["perfil"]
    c["anos_conserv"] = c["payback_meses_conserv"] / 12
    c["anos_otim"] = c["payback_meses_otim"] / 12
    cores = [COR_FOCO if (s == "Centro" and p == "apartamento Studio/1q") else COR_PAD
             for s, p in zip(c["suburb"], c["perfil"])]
    xmax = float(c["anos_conserv"].max())

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=c["cell"], x=c["payback_anos_base"], orientation="h", marker_color=cores,
        error_x=dict(type="data", symmetric=False,
                     array=c["anos_conserv"] - c["payback_anos_base"],
                     arrayminus=c["payback_anos_base"] - c["anos_otim"]),
        hovertemplate="%{y}<br>payback base %{x:.1f} anos<br>"
                      "faixa cenarios: %{customdata[0]:.1f}–%{customdata[1]:.1f}<extra></extra>",
        customdata=np.c_[c["anos_otim"], c["anos_conserv"]],
        showlegend=False,
    ))
    # rotulos como trace proprio, alinhados a direita depois do whisker do cenario conservador
    fig.add_trace(go.Scatter(
        y=c["cell"], x=c["anos_conserv"] + xmax * 0.015, mode="text",
        text=[f"{a:.1f} anos · yield {y * 100:.1f}%" for a, y in
              zip(c["payback_anos_base"], c["yield_liquido_base"])],
        textposition="middle right", textfont=dict(size=11, color="#333"),
        cliponaxis=False, showlegend=False, hoverinfo="skip",
    ))
    fig.update_layout(height=430, margin=dict(t=20, b=40, l=10, r=170),
                      xaxis=dict(range=[0, xmax * 1.06],
                                 title="payback (anos) — barra de erro = faixa conservador–otimista"))
    cap = ("As 8 celulas confiaveis (n_air ≥ 10 e n_viva ≥ 15). Em vermelho o foco da tese "
           "(`Centro · apartamento Studio/1q`). Melhor = `Centro · apartamento 2q`.")
    return "3. Ranking de payback — celulas confiaveis", cap, fig


def fig_sazonalidade(an_m: pd.DataFrame, bpm: pd.DataFrame, roi: pd.DataFrame):
    celulas = (roi[roi["confiavel"]].sort_values("payback_anos_base")
               [["suburb", "perfil"]].itertuples(index=False, name=None))
    celulas = list(celulas)
    fig = go.Figure()
    n = len(celulas)
    for i, (sub, prf) in enumerate(celulas):
        vis = (i == 0)
        m = an_m[(an_m["suburb"] == sub) & (an_m["perfil"] == prf)].sort_values("mes_num")
        obs = bpm[(bpm["suburb"] == sub) & (bpm["perfil"] == prf) & (bpm["mes"].str[:4] == "2025")]
        obs = obs.assign(mn=obs["mes"].str[5:7].astype(int)).sort_values("mn")
        fig.add_trace(go.Bar(x=[MES_NOME[k - 1] for k in m["mes_num"]], y=m["diaria"],
                             name="diaria projetada (R$)", marker_color=COR_PAD, visible=vis,
                             yaxis="y", hovertemplate="%{x}: R$ %{y:,.0f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=[MES_NOME[k - 1] for k in m["mes_num"]], y=m["ocupacao"] * 100,
                                 name="ocupacao projetada (%)", mode="lines+markers",
                                 line=dict(color=COR_FOCO), visible=vis, yaxis="y2",
                                 hovertemplate="%{x}: %{y:.0f}%<extra></extra>"))
        fig.add_trace(go.Scatter(x=[MES_NOME[k - 1] for k in obs["mn"]],
                                 y=obs["ocupacao_mediana"] * 100, name="ocupacao observada jan–abr (%)",
                                 mode="markers", marker=dict(color="#333", symbol="x", size=9),
                                 visible=vis, yaxis="y2",
                                 hovertemplate="%{x} obs.: %{y:.0f}%<extra></extra>"))
    botoes = []
    for i, (sub, prf) in enumerate(celulas):
        v = [False] * (3 * n)
        v[3 * i:3 * i + 3] = [True, True, True]
        botoes.append(dict(label=f"{sub} · {prf}", method="update", args=[{"visible": v}]))
    fig.update_layout(
        height=440, margin=dict(t=30, b=40),
        updatemenus=[dict(buttons=botoes, x=0, xanchor="left", y=1.18, yanchor="top")],
        yaxis=dict(title="diaria (R$)"),
        yaxis2=dict(title="ocupacao (%)", overlaying="y", side="right", range=[0, 100]),
        legend=dict(orientation="h", y=-0.2),
    )
    cap = ("Curva projetada dos 12 meses (cenario base): premissas de mercado por banda "
           "(alta dez–fev, ombro mar/nov, baixa abr–out) × fator de demanda da celula. Os `x` "
           "pretos sao a ocupacao observada de jan–abr — referencia da janela de scraping, "
           "estruturalmente subestimada quanto mais longe o mes.")
    return "2. Sazonalidade — diaria e ocupacao por mes", cap, fig


def fig_caracteristicas(tb: pd.DataFrame, am: pd.DataFrame):
    sig = tb[tb["significativo"]].copy()
    sig = sig.reindex(sig["dif_pct"].abs().sort_values().index)
    sig["rotulo"] = sig["atributo"].map(rotulo)
    am15 = am.reindex(am["dif_pp"].abs().sort_values().index).tail(15).copy()
    am15["rotulo"] = am15["amenidade"].map(rotulo)

    fig = make_subplots(rows=2, cols=1, row_heights=[0.32, 0.68], vertical_spacing=0.12,
                        subplot_titles=("Atributos significativos — diferença % (top vs bottom)",
                                        "Amenidades — diferença em p.p. (top − bottom)"))
    fig.add_trace(go.Bar(y=sig["rotulo"], x=sig["dif_pct"], orientation="h",
                         marker_color=np.where(sig["dif_pct"] > 0, COR_PAD, COR_FOCO),
                         hovertemplate="%{y}: %{x:+.0f}%<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Bar(y=am15["rotulo"], x=am15["dif_pp"], orientation="h",
                         marker_color=np.where(am15["significativo"], COR_PAD, "#b0b0b0"),
                         hovertemplate="%{y}: %{x:+.1f} p.p.<extra></extra>"), row=2, col=1)
    fig.update_yaxes(automargin=True)
    fig.update_layout(height=640, margin=dict(t=60, b=40), showlegend=False)
    cap = ("Regressao de demanda: R² = 0,12 — os atributos do anuncio explicam pouco; o que "
           "decide e perfil × localizacao. Superhost / favorito dos hospedes / notas de hospede "
           "NAO separam top de bottom. As amenidades que se destacam no top sao de <b>lazer de "
           "condominio</b> (sala de jogos, academia, piscina, sauna). Barras cinza = nao "
           "significativas.")
    return "4. O que separa top de bottom performers", cap, fig


def fig_tese(tc: pd.DataFrame):
    tc = tc.set_index("metrica")
    pay = tc.loc["payback_anos_base"]
    cells = list(pay.index)
    cores = [COR_FOCO if c.startswith("Centro - apartamento Studio/1q") else COR_PAD for c in cells]
    fig = go.Figure(go.Bar(x=[c.replace(" - ", "\n") for c in cells], y=pay.values.astype(float),
                           marker_color=cores,
                           text=[f"{v:.1f} anos" for v in pay.values.astype(float)],
                           textposition="outside"))
    fig.update_layout(height=400, margin=dict(t=20, b=60),
                      yaxis_title="payback (anos, cenario base)")
    cap = ("<b>Tese Seazone</b> (\"compacto studio/1q no Centro = aposta mais eficiente\"): "
           "<b>direcionalmente correta, a refinar</b>. `Centro · Studio/1q` (vermelho) fica em "
           "4o de 8 — o `apartamento 2q no Centro` paga-se ~25% mais rapido (mesma taxa de "
           "condominio, ~2× a receita liquida) e o Studio/1q rende melhor em Meia Praia. "
           "Ressalva forte: ~78% dos listings de `Centro · Studio/1q` sao de um unico owner "
           "(a propria Seazone), em poucos predios — o teste e parcialmente auto-referente.")
    return "5. Posicao sobre a tese dos compactos", cap, fig


def seleciona_dois(viva: pd.DataFrame, suburb: str, perfil: str) -> pd.DataFrame:
    """Os 2 imoveis mais baratos da celula, apos filtro de sanidade e dedup."""
    faixa = perfil.split(" ", 1)[1]
    d = viva[(viva["suburb"] == suburb) & (viva["perfil"] == perfil)].copy()
    d = d[(d["sale_price"] > 0) & (d["usable_area"] > 0)]
    d = d[d["usable_area"] >= AREA_MIN_FAIXA.get(faixa, 0)]
    rs_m2 = d["sale_price"] / d["usable_area"]
    d = d[rs_m2.between(2500, 18000)]
    d = d.drop_duplicates("link_url")
    d["_k"] = (d["sale_price"] / 1000).round()
    d = d.drop_duplicates(["_k", "usable_area", "bedrooms", "bathrooms", "parking_spaces"])
    return d.nsmallest(2, "sale_price")


def _card(row: pd.Series, bairro: str, perfil: str, payback_anos: float,
          n_air: int, n_viva: int, grupo: str) -> str:
    perfil_leg = perfil[0].upper() + perfil[1:]
    tag_cls, tag_txt = ("tag-top", "Top retorno") if grupo == "top" else ("tag-alt", "Alternativa")
    condo = row["monthly_condo_fee"]
    condo_txt = f"{brl(condo)}/mês" if pd.notna(condo) and condo > 10 else "não informado"
    link = row["link_url"]
    return f"""<div class="card">
 <span class="tag {tag_cls}">{tag_txt}</span>
 <h3>{bairro} — {perfil_leg}</h3>
 <div class="preco">{brl(row['sale_price'])}</div>
 <ul class="meta">
  <li>Área útil: {row['usable_area']:.0f} m²</li>
  <li>{int(row['bedrooms'])} q · {int(row['bathrooms'])} banh. · {int(row['parking_spaces'])} vaga(s)</li>
  <li>Condomínio: {condo_txt}</li>
  <li>Payback estimado: {payback_anos:.1f} anos (cenário base)</li>
 </ul>
 <div class="amostra">amostra da célula: n_air={n_air} · n_venda={n_viva}</div>
 <a class="btn" href="{link}" target="_blank" rel="noopener">Ver anúncio no VivaReal ↗</a>
</div>"""


def secao_indicacao(roi: pd.DataFrame, viva: pd.DataFrame):
    conf = roi[roi["confiavel"]].sort_values("payback_meses_base").reset_index(drop=True)
    cards = []
    for i in range(4):
        c = conf.loc[i]
        grupo = "top" if i < 2 else "alt"
        picks = seleciona_dois(viva, c["suburb"], c["perfil"])
        for _, row in picks.iterrows():
            cards.append(_card(row, c["suburb"], c["perfil"], c["payback_anos_base"],
                               int(c["n_com_inferencia"]), int(c["n_viva"]), grupo))
    cap = ("As <b>2 melhores</b> combinações `bairro × perfil` do ranking de payback confiável "
           "(<i>Top retorno</i>) e a <b>3ª e 4ª</b> (<i>Alternativa</i>). De cada uma, os 2 "
           "imóveis mais baratos do VivaReal após remover duplicatas e anúncios com área/preço "
           "por m² implausível. O <b>payback é o da célula</b> (mediana `bairro × perfil`, cenário "
           "base) — não do imóvel específico. O bairro é a classificação `suburb` do VivaReal; o "
           "link leva ao anúncio original (preço e disponibilidade podem ter mudado). "
           "Levantamento a partir dos dados — não é recomendação de investimento.")
    html = f"<div class='cards'>{''.join(cards)}</div>"
    return "6. Indicação de compra — 8 imóveis do VivaReal", cap, html


# --------------------------------------------------------------------------- #
def main() -> None:
    d = carregar()
    figs = [
        fig_mapa(d["roi_bairro_perfil"]),
        fig_sazonalidade(d["anualizacao_mensal"], d["metricas_bairro_perfil_mes"],
                         d["roi_bairro_perfil"]),
        fig_ranking(d["roi_bairro_perfil"]),
        fig_caracteristicas(d["caracteristicas_top_bottom"], d["caracteristicas_amenidades"]),
        fig_tese(d["tese_compactos"]),
    ]

    partes = []
    for i, (titulo, cap, fig) in enumerate(figs):
        html = fig.to_html(full_html=False,
                           include_plotlyjs="inline" if i == 0 else False,
                           config={"displaylogo": False})
        # o aviso sobre ocupacao acompanha o grafico de sazonalidade (onde o dado observado aparece)
        aviso = f"<div class='aviso'>{AVISO}</div>\n" if "Sazonalidade" in titulo else ""
        partes.append(f"<h2>{titulo}</h2>\n<div class='cap'>{cap}</div>\n{aviso}{html}")

    viva = pd.read_parquet(DIR_INTERIM / "vivareal.parquet")
    t6, c6, cards_html = secao_indicacao(d["roi_bairro_perfil"], viva)
    partes.append(f"<h2>{t6}</h2>\n<div class='cap'>{c6}</div>\n{cards_html}")

    doc = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Dashboards — Analise de investimento short stay Itapema</title>
<style>
 body{{font-family:system-ui,-apple-system,Segoe UI,Arial,sans-serif;max-width:1120px;
   margin:24px auto;padding:0 18px;color:#1a1a1a;line-height:1.5}}
 h1{{font-size:1.55rem;margin-bottom:4px}} .sub{{color:#666;margin-top:0}}
 h2{{margin-top:44px;border-top:1px solid #e2e2e2;padding-top:22px;font-size:1.15rem}}
 .cap{{color:#555;font-size:.92rem;margin:2px 0 10px}}
 .aviso{{background:#fff3cd;border:1px solid #ffe08a;padding:12px 16px;border-radius:6px;
   font-size:.9rem;margin:14px 0 8px}}
 code{{background:#f2f2f2;padding:1px 4px;border-radius:3px}}
 .cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;
   margin-top:12px}}
 .card{{border:1px solid #e2e2e2;border-radius:10px;padding:14px 16px;background:#fff;
   display:flex;flex-direction:column;gap:8px}}
 .card h3{{margin:2px 0;font-size:1rem}}
 .card .preco{{font-size:1.15rem;font-weight:700;color:#1a7a3a}}
 .card .meta{{list-style:none;padding:0;margin:0;font-size:.86rem;color:#444;
   display:flex;flex-direction:column;gap:3px}}
 .card .amostra{{font-size:.76rem;color:#888}}
 .card .btn{{margin-top:auto;display:inline-block;text-align:center;background:{COR_PAD};
   color:#fff;text-decoration:none;padding:7px 10px;border-radius:6px;font-size:.85rem}}
 .tag{{align-self:flex-start;font-size:.72rem;font-weight:700;text-transform:uppercase;
   letter-spacing:.4px;padding:3px 8px;border-radius:999px}}
 .tag-top{{background:#e3f4e8;color:#1a7a3a}}
 .tag-alt{{background:#e8eef6;color:#2c5a8f}}
</style></head><body>
<h1>Analise de investimento short stay — Itapema (SC)</h1>
<p class="sub">Gerado em {datetime.now():%Y-%m-%d %H:%M} a partir de <code>data/processed/</code>.
Recomendacao e detalhes em <code>relatorio.md</code>; metodologia por etapa em
<code>outputs/reports/</code>.</p>
{"".join(partes)}
</body></html>"""

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(doc, encoding="utf-8")
    kb = SAIDA.stat().st_size / 1024
    print(f"Dashboard escrito em {SAIDA.relative_to(RAIZ)} ({kb:,.0f} KB, {len(figs)} figuras)")


if __name__ == "__main__":
    main()
