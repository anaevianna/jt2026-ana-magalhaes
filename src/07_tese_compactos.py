"""Etapa 6 -- Teste da tese dos compactos no Centro.

Tese da Seazone: "Apartamentos compactos (studio/1q) na regiao do Centro seriam
a aposta mais eficiente."

Consolida os numeros ja produzidos (ROI da Etapa 4, demanda observada da Etapa 2,
caracteristicas da Etapa 5) para uma celula-foco `Centro x apartamento Studio/1q`
vs a referencia `Centro x apartamento 2q` e alternativas. NAO recalcula nada.
Escreve `data/processed/tese_compactos.parquet` + `outputs/reports/tese_compactos.md`
(com uma secao `## Posicao` pronta para o relatorio final).

>>> A ocupacao inferida da Etapa 2 e APENAS REFERENCIA COMPARATIVA (reservas
    feitas entre 06 e 20/jan/2025). A taxa real pode ser bem diferente. <<<
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DIR_PROC = RAIZ / "data" / "processed"
DIR_INTERIM = RAIZ / "data" / "interim"
REL = RAIZ / "outputs" / "reports" / "tese_compactos.md"

FOCO = ("Centro", "apartamento Studio/1q")
REF = ("Centro", "apartamento 2q")
ALT = ("Meia Praia", "apartamento Studio/1q")
CELULAS = [FOCO, REF, ALT, ("Centro", "apartamento 3q"), ("Morretes", "apartamento 2q")]

AMEN_TOP = ["am_sala_jogos", "am_academia", "am_piscina", "am_elevador", "am_sauna"]

R: list[str] = []


def log(txt: str = "") -> None:
    R.append(txt)
    try:
        print(txt)
    except UnicodeEncodeError:
        print(txt.encode("ascii", "replace").decode())


def md(df: pd.DataFrame) -> str:
    return "_(vazio)_" if df.empty else df.to_markdown(index=False)


def rs(x) -> str:
    return "—" if pd.isna(x) else f"R$ {x:,.0f}"


# --------------------------------------------------------------------------- #
def main() -> None:
    roi = pd.read_parquet(DIR_PROC / "roi_bairro_perfil.parquet")
    custos = pd.read_parquet(DIR_PROC / "custos_bairro_perfil.parquet")
    an = pd.read_parquet(DIR_PROC / "anualizacao_bairro_perfil.parquet")
    bpm = pd.read_parquet(DIR_PROC / "metricas_bairro_perfil_mes.parquet")
    perf = pd.read_parquet(DIR_PROC / "performance_listing.parquet")
    amen_l = pd.read_parquet(DIR_PROC / "amenidades_listing.parquet")
    d = pd.read_parquet(DIR_INTERIM / "details.parquet")
    v = pd.read_parquet(DIR_INTERIM / "vivareal.parquet")

    cleaning_perfil = d.groupby("perfil")["cleaning_fee"].median()
    jan = bpm[bpm["mes"] == "2025-01"].set_index(["suburb", "perfil"])

    def get1(df, sub, prf, col, default=np.nan):
        m = df[(df["suburb"] == sub) & (df["perfil"] == prf)]
        return m[col].iloc[0] if len(m) else default

    def metricas(sub, prf) -> dict:
        m = {}
        m["n_com_inferencia"] = get1(roi, sub, prf, "n_com_inferencia")
        m["n_viva"] = get1(custos, sub, prf, "n_viva")
        m["confiavel"] = int(bool(get1(roi, sub, prf, "confiavel", False)))
        m["preco_aquisicao"] = get1(custos, sub, prf, "preco_aquisicao")
        m["sale_p25"] = get1(custos, sub, prf, "sale_p25")
        m["sale_p75"] = get1(custos, sub, prf, "sale_p75")
        m["condo_mensal"] = get1(custos, sub, prf, "condo_mensal")
        m["iptu_anual"] = get1(custos, sub, prf, "iptu_anual")
        m["cleaning_fee_mediana_perfil"] = cleaning_perfil.get(prf, np.nan)
        m["diaria_base"] = get1(an, sub, prf, "diaria_base")
        m["fator_demanda"] = get1(an, sub, prf, "fator_demanda")
        m["receita_bruta_base"] = get1(roi, sub, prf, "receita_bruta_base")
        m["receita_liquida_base"] = get1(roi, sub, prf, "receita_liquida_base")
        for cen in ["conserv", "base", "otim"]:
            m[f"payback_meses_{cen}"] = get1(roi, sub, prf, f"payback_meses_{cen}")
        m["payback_anos_base"] = get1(roi, sub, prf, "payback_anos_base")
        m["yield_liquido_base"] = get1(roi, sub, prf, "yield_liquido_base")
        m["ocup_mediana_jan"] = (jan.loc[(sub, prf), "ocupacao_mediana"]
                                 if (sub, prf) in jan.index else np.nan)
        jf = bpm[(bpm["suburb"] == sub) & (bpm["perfil"] == prf)
                 & (bpm["mes"].isin(["2025-01", "2025-02"]))]
        m["dias_reservados_total_janfev"] = int(jf["dias_reservados_total"].sum())
        return m

    comp = pd.DataFrame({f"{s} - {p}": metricas(s, p) for s, p in CELULAS})
    comp.index.name = "metrica"
    comp.reset_index().to_parquet(DIR_PROC / "tese_compactos.parquet", index=False)

    # --- ocupacao de janeiro por perfil (todos os bairros) ---
    lm = pd.read_parquet(DIR_PROC / "metricas_listing_mes.parquet")
    ljan = lm[(lm["mes"] == "2025-01") & lm["tem_inferencia"]]
    ocup_jan_perfil = ljan.groupby("perfil")["ocupacao_inferida"].median()

    # --- shares Studio/1q ---
    sh_air_apto = (d["perfil"] == "apartamento Studio/1q").mean()
    sh_air_todos = d["perfil"].str.contains("Studio/1q", regex=False).mean()
    sh_viva_apto = (v["perfil"] == "apartamento Studio/1q").mean()
    sh_viva_todos = v["perfil"].str.contains("Studio/1q", regex=False).mean()

    # --- amenidades da celula-foco vs universo ---
    foco_ids = set(perf[(perf["suburb"] == FOCO[0]) & (perf["perfil"] == FOCO[1])]["airbnb_listing_id"])
    am = amen_l.set_index("airbnb_listing_id")
    foco_am = am.loc[am.index.intersection(foco_ids), AMEN_TOP].mean() * 100
    geral_am = am[AMEN_TOP].mean() * 100

    # --- concentracao de proprietario na celula-foco (e na referencia) ---
    def concentracao(sub, prf):
        dd = d[d["airbnb_listing_id"].isin(
            perf[(perf["suburb"] == sub) & (perf["perfil"] == prf)]["airbnb_listing_id"])]
        if not len(dd):
            return 0, 0, np.nan
        vc = dd["owner_id"].value_counts()
        return len(dd), int(dd["owner_id"].nunique()), vc.iloc[0] / len(dd)
    foco_n, foco_owners, foco_top_owner = concentracao(*FOCO)
    ref_n, ref_owners, ref_top_owner = concentracao(*REF)

    # --- ranking payback confiaveis ---
    rc = roi[roi["confiavel"]].sort_values("payback_meses_base").reset_index(drop=True)
    rc["cell"] = rc["suburb"] + " - " + rc["perfil"]
    pos_foco = int(rc.index[(rc["suburb"] == FOCO[0]) & (rc["perfil"] == FOCO[1])][0]) + 1

    f = comp[f"{FOCO[0]} - {FOCO[1]}"]
    r_ = comp[f"{REF[0]} - {REF[1]}"]
    alt = comp[f"{ALT[0]} - {ALT[1]}"]

    # ------------------------------------------------------------------ relatorio
    log("# Relatorio — Teste da tese dos compactos no Centro (Etapa 6)")
    log()
    log(f"_Gerado em {datetime.now():%Y-%m-%d %H:%M}. Consolida ROI (Etapa 4), demanda observada "
        f"(Etapa 2) e caracteristicas (Etapa 5). Nao recalcula nada._")
    log()
    log("> ## AVISO IMPORTANTE — a ocupacao inferida (Etapa 2) e APENAS REFERENCIA")
    log("> ")
    log("> Toda ocupacao/`dias_reservados` aqui mede so reservas feitas entre 06 e 20/jan/2025. "
        "Serve para comparar perfis entre si, nao como taxa real. Payback e yield usam a receita "
        "projetada (Etapa 3), com ocupacao de **benchmark de mercado** por banda sazonal.")
    log()

    log("## A tese")
    log()
    log("> *\"Apartamentos compactos (studio/1q) na regiao do Centro seriam a aposta mais "
        "eficiente.\"*")
    log()
    log("**Da para testar** com os dados: posicao do `Centro x apartamento Studio/1q` no ranking "
        "de payback/yield; vantagem de preco de entrada; taxa de reserva de curto prazo; custo "
        "fixo (condominio).  \n**Nao da para testar**: se \"compactos seguram melhor na baixa "
        "temporada\" — a janela observada tem 14 dias e nao permite inferir sazonalidade. Em vez "
        "disso olhamos a **demanda de curto prazo** (ocupacao observada de janeiro).")
    log()

    log("## Checagem de amostra (enunciado: studio/1q = 14% do Airbnb, 5% do VivaReal)")
    log()
    log(f"- `apartamento Studio/1q`: **{sh_air_apto*100:.1f}%** do Airbnb (`details`), "
        f"**{sh_viva_apto*100:.1f}%** do VivaReal. Incluindo `casa Studio/1q`: "
        f"{sh_air_todos*100:.1f}% / {sh_viva_todos*100:.1f}%.")
    log(f"- Celula-foco `Centro x Studio/1q`: lado Airbnb **n={int(f['n_com_inferencia'])} com "
        f"inferencia**, lado VivaReal **fino (n={int(f['n_viva'])} anuncios de venda)** → a "
        f"mediana de preco de entrada e fragil. Faixa p25–p75: {rs(f['sale_p25'])} – "
        f"{rs(f['sale_p75'])}.")
    log(f"- **Concentracao de proprietario**: dos {foco_n} listings de `Centro x Studio/1q`, "
        f"**{foco_top_owner*100:.0f}% sao de um unico owner** (apenas {foco_owners} owners "
        f"distintos) — e o `owner_id` da propria **Seazone**. A referencia `Centro x 2q` tem "
        f"{ref_owners} owners (maior: {ref_top_owner*100:.0f}%). Ou seja, a celula-foco mede em "
        f"boa parte a **carteira gerida da propria Seazone** em poucos predios — o teste da tese e "
        f"parcialmente auto-referente.")
    log()

    log("## Comparativo multidimensional")
    log()
    linhas = [
        ("n_com_inferencia", "n com inferencia (Airbnb)", "{:.0f}"),
        ("n_viva", "n anuncios (VivaReal)", "{:.0f}"),
        ("confiavel", "confiavel (1=sim)", "{:.0f}"),
        ("preco_aquisicao", "preco aquisicao (mediana)", "R$ {:,.0f}"),
        ("sale_p25", "preco p25", "R$ {:,.0f}"),
        ("sale_p75", "preco p75", "R$ {:,.0f}"),
        ("condo_mensal", "condominio/mes", "R$ {:,.0f}"),
        ("iptu_anual", "IPTU/ano (premissa)", "R$ {:,.0f}"),
        ("cleaning_fee_mediana_perfil", "cleaning_fee (perfil, repasse)", "R$ {:,.0f}"),
        ("diaria_base", "diaria base (alta temp.)", "R$ {:,.0f}"),
        ("fator_demanda", "fator de demanda", "{:.2f}"),
        ("receita_bruta_base", "receita bruta anual (base)", "R$ {:,.0f}"),
        ("receita_liquida_base", "receita liquida anual (base)", "R$ {:,.0f}"),
        ("payback_anos_base", "payback anos (base)", "{:.1f}"),
        ("payback_meses_conserv", "payback meses (conserv)", "{:.0f}"),
        ("payback_meses_base", "payback meses (base)", "{:.0f}"),
        ("payback_meses_otim", "payback meses (otim)", "{:.0f}"),
        ("yield_liquido_base", "yield liquido a.a. (base)", "{:.1%}"),
        ("ocup_mediana_jan", "ocupacao mediana jan (obs.)", "{:.2f}"),
        ("dias_reservados_total_janfev", "dias reservados jan+fev (obs.)", "{:.0f}"),
    ]
    tab = {"metrica": [lbl for _, lbl, _ in linhas]}
    for col in comp.columns:
        tab[col] = []
        for k, _lbl, fmt in linhas:
            val = comp.loc[k, col]
            tab[col].append("—" if pd.isna(val) else fmt.format(val))
    log(md(pd.DataFrame(tab)))
    log()

    log("## Ranking de payback — celulas confiaveis (cenario base)")
    log()
    rr = rc[["cell", "n_com_inferencia", "n_viva", "preco_aquisicao",
             "payback_anos_base", "yield_liquido_base"]].copy()
    rr["preco_aquisicao"] = rr["preco_aquisicao"].map(rs)
    rr["payback_anos_base"] = rr["payback_anos_base"].round(1)
    rr["yield_liquido_base"] = (rr["yield_liquido_base"] * 100).round(1)
    rr.insert(0, "#", range(1, len(rr) + 1))
    rr["foco"] = np.where((rc["suburb"] == FOCO[0]) & (rc["perfil"] == FOCO[1]), "<<<", "")
    log(md(rr))
    log(f"\n`Centro x apartamento Studio/1q` = **{pos_foco}o de {len(rc)}** entre as confiaveis.")
    log()

    log("## Demanda de curto prazo por perfil (ocupacao observada de janeiro, todos os bairros)")
    log()
    oj = ocup_jan_perfil.reindex(
        ["apartamento Studio/1q", "apartamento 2q", "apartamento 3q", "apartamento 4q+"]
    ).round(3)
    log(md(oj.rename("ocup_mediana_jan").reset_index()))
    log("_`apartamento Studio/1q` tem a maior taxa de reserva de curtissimo prazo — coerente com "
        "a tese (compacto = mais liquido)._")
    log()

    log("## Amenidades 'de top performer' na celula-foco vs universo")
    log()
    am_tab = pd.DataFrame({
        "amenidade": [a[3:] for a in AMEN_TOP],
        "% Centro Studio/1q": foco_am.round(1).values,
        "% universo (612)": geral_am.round(1).values,
    })
    log(md(am_tab))
    log(f"_Os Studio/1q do Centro estao **muito ACIMA** do universo nas amenidades de lazer de "
        f"condominio (piscina {foco_am['am_piscina']:.0f}% vs {geral_am['am_piscina']:.0f}%, "
        f"academia {foco_am['am_academia']:.0f}% vs {geral_am['am_academia']:.0f}%, sala de jogos "
        f"{foco_am['am_sala_jogos']:.0f}% vs {geral_am['am_sala_jogos']:.0f}%) — sao unidades "
        f"pequenas em torres novas com estrutura completa. **Ponto a favor da tese** (o perfil "
        f"carrega os atributos que mais correlacionam com reserva na Etapa 5). Ressalva: isso "
        f"reflete a carteira concentrada (~{foco_top_owner*100:.0f}% de um owner, poucos predios) "
        f"— nao e propriedade geral de \"studio no Centro\"._")
    log()

    log("## A favor da tese")
    log()
    log(f"- **Menor ticket de entrada do Centro**: mediana {rs(f['preco_aquisicao'])} "
        f"(vs {rs(r_['preco_aquisicao'])} do 2q e {rs(comp.loc['preco_aquisicao', 'Centro - apartamento 3q'])} do 3q).")
    log(f"- **Maior demanda de curto prazo**: ocupacao mediana de janeiro "
        f"{oj['apartamento Studio/1q']:.2f} vs {oj['apartamento 2q']:.2f} (2q) e "
        f"{oj['apartamento 3q']:.2f} (3q).")
    log(f"- **`cleaning_fee` menor**: R$ {f['cleaning_fee_mediana_perfil']:.0f} vs "
        f"R$ {r_['cleaning_fee_mediana_perfil']:.0f} do 2q (e repasse — menos atrito por reserva "
        f"curta).")
    log("- Unidades pequenas (Studio/1q + 2q) na faixa Centro/Meia Praia ocupam o **topo do "
        f"ranking** de payback confiavel ({', '.join(rc['cell'].head(4))}).")
    log()

    log("## Contra / a refinar")
    log()
    dpb = (f["payback_meses_base"] - r_["payback_meses_base"]) / r_["payback_meses_base"] * 100
    log(f"- **`Centro x apartamento 2q` paga-se mais rapido**: {r_['payback_anos_base']:.1f} anos "
        f"vs {f['payback_anos_base']:.1f} do Studio/1q (base) — o Studio/1q e **{dpb:.0f}% mais "
        f"lento**.")
    log(f"- O 2q gera **quase o dobro da receita liquida** ({rs(r_['receita_liquida_base'])}/ano "
        f"vs {rs(f['receita_liquida_base'])}) com **condominio igual** "
        f"(R$ {r_['condo_mensal']:.0f} = R$ {f['condo_mensal']:.0f}) e entrada so "
        f"~{(r_['preco_aquisicao']/f['preco_aquisicao']-1)*100:.0f}% maior.")
    log(f"- **O Studio/1q rende melhor em Meia Praia** ({alt['payback_anos_base']:.1f} anos) do "
        f"que no Centro ({f['payback_anos_base']:.1f}) → \"no Centro\" nao e onde o Studio/1q e "
        f"mais eficiente.")
    log(f"- **Celula-foco pouco representativa**: {foco_top_owner*100:.0f}% dos listings sao de um "
        f"unico owner (a Seazone), em poucos predios; amostra de venda fina (n_viva "
        f"{int(f['n_viva'])}). O sinal e mais \"a carteira atual da Seazone\" do que \"o mercado "
        f"de studios do Centro\".")
    log()

    log("## Posicao")
    log()
    log(f"**A tese esta direcionalmente correta, mas precisa de refinamento.** A logica de fundo "
        f"— unidade compacta, ticket baixo, alta liquidez — se confirma: as quatro melhores "
        f"combinacoes confiaveis por payback sao todas de 1–2 quartos "
        f"({', '.join(rc['cell'].head(4))}), e o `apartamento Studio/1q` tem a maior taxa de "
        f"reserva de curto prazo observada (ocupacao mediana de janeiro "
        f"{oj['apartamento Studio/1q']:.0%} vs ~{oj['apartamento 2q']:.0%} dos demais perfis) e o "
        f"menor ticket de entrada no Centro (mediana {rs(f['preco_aquisicao'])}). "
        f"Porem, restringir a recomendacao a *Studio/1q no Centro* deixa retorno na mesa: o "
        f"`apartamento 2q no Centro` paga-se em ~{r_['payback_anos_base']:.1f} anos (cenario base) "
        f"contra ~{f['payback_anos_base']:.1f} do Studio/1q ({dpb:.0f}% mais rapido), porque gera "
        f"quase o dobro da receita liquida ({rs(r_['receita_liquida_base'])} vs "
        f"{rs(f['receita_liquida_base'])}/ano) com condominio identico "
        f"(R$ {f['condo_mensal']:.0f}/mes) e entrada so "
        f"~{(r_['preco_aquisicao']/f['preco_aquisicao']-1)*100:.0f}% maior. Alem disso o Studio/1q "
        f"rende melhor em Meia Praia ({alt['payback_anos_base']:.1f} anos) que no Centro. "
        f"**Recomendacao**: manter a logica da tese, mas priorizar o **2 quartos no Centro** como "
        f"aposta principal e o **Studio/1q (Centro ou Meia Praia)** como opcao de menor capital. "
        f"**Ressalvas**: a celula `Centro x Studio/1q` e ~{foco_top_owner*100:.0f}% da carteira de "
        f"um unico owner (a propria Seazone), em poucos predios de estrutura completa — o teste e "
        f"parcialmente auto-referente e nao representa o mercado geral de studios do Centro; a "
        f"amostra de venda e fina ({int(f['n_viva'])} anuncios); toda a ocupacao usada e "
        f"referencia da janela de 06–20/jan/2025, nao taxa real; e os atributos do imovel explicam "
        f"pouco da demanda (Etapa 5, R²=0,12) — o que decide e perfil x localizacao.")
    log()

    log("## Conferencia")
    log()
    log(f"- payback_meses_base — foco {f['payback_meses_base']:.0f} · ref {r_['payback_meses_base']:.0f} "
        f"(bate com roi_bairro_perfil).")
    log(f"- `tese_compactos.parquet`: {comp.shape[0]} metricas x {comp.shape[1]} celulas.")
    log()

    REL.parent.mkdir(parents=True, exist_ok=True)
    REL.write_text("\n".join(R), encoding="utf-8")
    print(f"\nRelatorio salvo em {REL.relative_to(RAIZ)}")
    print(f"Tabela: data/processed/tese_compactos.parquet")


if __name__ == "__main__":
    main()
