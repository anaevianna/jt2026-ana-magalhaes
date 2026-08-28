# Relatorio de limpeza — Etapa 1b

_Gerado em 2026-08-27 23:36. Fonte: CSVs brutos em Desafio/Bases/ (nao modificados). Saida: data/interim/*.parquet._

## Details
- linhas: 4441 -> 4441 (nenhuma removida)
- colunas: 35 -> 35 (dropadas: latitude, longitude, min_nights; adicionadas: sem_avaliacao, ativo, perfil)
- tokens de ausencia convertidos p/ NaN: 5453
- convertidas p/ numero: 15 colunas | p/ booleano: 4 | p/ data: aquisition_date
- sem_avaliacao = True: 1540 (34.7%)
- ativo = True: 999 (22.5%)
- distribuicao de `perfil` (top 12):
    apartamento 3q               1759
    apartamento 2q               1312
    apartamento 4q+              368
    apartamento Studio/1q        271
    outros Studio/1q             213
    casa 3q                      147
    casa 2q                      135
    casa Studio/1q               100
    casa 4q+                     61
    outros 2q                    21
    hotel Studio/1q              21
    hotel 2q                     14

## Mesh
- linhas: 4441 -> 4441 (nenhuma removida)
- tokens de ausencia convertidos p/ NaN: 5
- `suburb`: 15 grafias apos normalizacao; 159 linhas renomeadas
    ''                           -> 'Sem bairro'
    'Alto Sao Bento'             -> 'Alto São Bento'
    'Jardim Praiamar'            -> 'Jardim Praia Mar'
    'Lameiro'                    -> 'Sem bairro'
    'Sertao do Trombudo'         -> 'Sertão do Trombudo'
    'Sertaozinho'                -> 'Sertãozinho'
    'Varzea'                     -> 'Várzea'
- contagem por `suburb` (pos-normalizacao):
    Meia Praia                   2860
    Centro                       657
    Morretes                     441
    Tabuleiro dos Oliveiras      129
    Casa Branca                  88
    Alto São Bento               62
    Ilhota                       56
    Várzea                       43
    Canto da Praia               28
    Sertão do Trombudo           22
    Sertãozinho                  21
    Leopoldo Zarling             18
    Sem bairro                   6
    Areal                        5
    Jardim Praia Mar             5

## Hosts
- linhas: 4440 -> 4440 (nenhuma removida; 3057 owner_id distintos, duplicatas mantidas)
- colunas: 11 -> 9 (dropadas: response_rate_shown, response_time_shown)
- tokens de ausencia convertidos p/ NaN: 8880

## Price_AV
- linhas: 118839 -> 118839 (nenhuma removida)
- colunas: 4 -> 4 (nenhuma alterada; apenas conversao de tipos)
- `date`: 2025-01-06 a 2025-04-20 | nao parseaveis: 0
- `price`: nulos 0

## VivaReal
- linhas: 8329 -> 8044
    - duplicatas de linha inteira removidas: 35
    - duplicatas adicionais por listing_id removidas: 1
    - apos dedup: 8293
    - removidas por listing_type != apartamento/casa: 249 ({'terreno': 160, 'comercial': 79, 'outros': 10})
- colunas: 22 -> 23 (adicionada: perfil)
- tokens de ausencia convertidos p/ NaN: 21958
- convertidas p/ numero: 8 colunas (outliers mantidos, sem aparo)
- `suburb`: 16 grafias apos normalizacao; 160 linhas renomeadas
    ''                           -> 'Sem bairro'
    'CENTRO'                     -> 'Centro'
    'Itapema'                    -> 'Sem bairro'
    'MEIA PRAIA'                 -> 'Meia Praia'
    'Meia Praia - Frente Mar'    -> 'Meia Praia'
    'Meia praia'                 -> 'Meia Praia'
    'Ocean Tower'                -> 'Meia Praia'
    'Sertão Do Trombudo'         -> 'Sertão do Trombudo'
    'Taboleiro'                  -> 'Tabuleiro dos Oliveiras'
    'Tabuleiro'                  -> 'Tabuleiro dos Oliveiras'
    'Varzea'                     -> 'Várzea'
    'meia praia'                 -> 'Meia Praia'
- `monthly_condo_fee` ausente: 2387 (29.7%) | `yearly_iptu` ausente: 2615 (32.5%)
- distribuicao de `perfil` (top 12):
    apartamento 3q               3192
    apartamento 4q+              2313
    apartamento 2q               1829
    casa 2q                      233
    casa 3q                      228
    apartamento Studio/1q        163
    casa 4q+                     83
    casa Studio/1q               3

## Arquivos gravados
- data\interim\details.parquet  (4441 linhas x 35 colunas)
- data\interim\mesh.parquet  (4441 linhas x 8 colunas)
- data\interim\hosts.parquet  (4440 linhas x 9 colunas)
- data\interim\price.parquet  (118839 linhas x 4 colunas)
- data\interim\vivareal.parquet  (8044 linhas x 23 colunas)