# Contexto do Projeto

Estou participando do **Hackathon Jovens Talentos AI Builder 2026 da Seazone**. O desafio é analisar dados do mercado imobiliário de **Itapema (SC)** — anúncios de Airbnb e de venda (VivaReal) — e entregar uma **recomendação de investimento imobiliário para short stay**.

## Objetivo Central

Identificar a combinação **perfil de imóvel × localização** que maximiza o ROI (receita estimada ÷ preço de aquisição), usando a receita do período observado como base comparativa entre perfis, validação cruzada por reviews, e uma estimativa anualizada com premissas sazonais explícitas para o cálculo final de retorno. A análise de características e localizações serve para qualificar a recomendação e orientar a operação.

## Regra de Conduta

**Em qualquer etapa**, se identificar inconsistências, conflitos nos dados, resultados inesperados ou decisões ambíguas: **pare e me pergunte antes de seguir.** Não assuma, não corrija silenciosamente, não prossiga com premissas próprias. Toda manipulação, tratamento ou decisão sobre os dados precisa da minha aprovação explícita.

## Dados

São 5 arquivos CSV no repositório, organizados como star schema:

- **Details_Itapema.csv** (fato) — 4.441 anúncios Airbnb: tipo de imóvel, quartos, ratings, amenidades, cleaning_fee, owner_id
- **Mesh_Ids_Data_Itapema.csv** (dimensão localização) — lat/long, bairro. Liga com Details por `airbnb_listing_id`
- **Hosts_ids_Itapema.csv** (dimensão anfitrião) — superhost, tempo como host, taxa de resposta. Liga com Details por `owner_id`. Prioridade baixa.
- **Price_AV_Itapema.csv** (fato preços) — snapshots de disponibilidade com preço por data. São 3 capturas (6/jan, 7/jan, 20/jan de 2025). Datas que somem entre capturas = proxy de reserva. Liga por `airbnb_listing_id`
- **VivaReal_Itapema.csv** (fato vendas) — anúncios de venda: preço, área, condomínio, bairro. Sem chave direta com Airbnb; cruza por bairro + perfil

**NÃO unificar em tabelão.** Manter como star schema com joins sob demanda.

## Entregáveis Finais

- `README.md` — link do vídeo (primeira linha) + como rodar
- `relatorio.md` — recomendação final + posição sobre a tese dos compactos no Centro
- `ai-log/` — conversas com IA exportadas em texto
- Dashboards/visualizações que embasam a recomendação
- Código reproduzível
