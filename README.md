# Votação de deputados parceiros em MG, Eleições 2026

Dashboard: https://claude.ai/artifact/MM64cSQ9WkdjAJA3cRqGSj

## Fonte
TSE, Portal de Dados Abertos (arquivos gerados em 28/11/2026):
- `votacao_candidato_munzona_2026.zip` (recorte MG): votos por candidato, município e zona
- `detalhe_votacao_munzona_2026.zip` (recorte MG): aptos, comparecimento e votos válidos por cargo

## Arquivos
- `dados/extrai_tse.py`: lê os CSVs do TSE e gera `dados/votacao_2026.json` (12 candidatos, incluindo Andréia de Jesus)
  (`python3 dados/extrai_tse.py <votacao_..._MG.csv> <detalhe_..._MG.csv> dados/votacao_2026.json`)
- `dados/gera_csv.py`: gera `dados/votacao_deputados_mg_2026.csv`, base do dashboard
- `dashboard/index.html`: código da página do dashboard

## Critérios
- % dos válidos = votos nominais do candidato ÷ votos válidos do cargo (nominais + legenda).
- "Ervália Muriaé" tratado como dois municípios: Ervália e Muriaé.

## Dashboard Bella Gonçalves
https://claude.ai/artifact/3HEk6vEvoDytw1BNBYW9MU
- `dados/bella_goncalves_2026.csv`: votos dela em MG e nos 19 municípios (recorte de `votacao_deputados_mg_2026.csv`)
- `dashboard/bella_goncalves.html`: código da página, com seleção de municípios
