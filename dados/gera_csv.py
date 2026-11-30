"""Gera dados/votacao_deputados_mg_2026.csv a partir de dados/votacao_2026.json (extraído dos arquivos oficiais do TSE)."""
import json, csv, pathlib
base = pathlib.Path(__file__).parent
d = json.load(open(base/'votacao_2026.json'))
NOMES={'LENINHA':'Leninha','ROGÉRIO CORREIA':'Rogério Correia','PADRE JOÃO':'Padre João','BELLA GONÇALVES':'Bella Gonçalves','IZA LOURENÇA':'Iza Lourença','BEATRIZ CERQUEIRA':'Beatriz Cerqueira','ADRIANA SOUZA':'Adriana Souza','LOHANNA':'Lohanna','ANA PIMENTEL':'Ana Pimentel','DUDA SALABERT':'Duda Salabert','LELECO PIMENTEL':'Leleco Pimentel','ANDRÉIA DE JESUS':'Andréia de Jesus'}
SIT={'ELEITO POR QP':'Eleito por QP','ELEITO POR MÉDIA':'Eleito por média','SUPLENTE':'Suplente','NÃO ELEITO':'Não eleito'}
cols = ['cargo','grupo','candidato','numero','partido','situacao','municipio','votos','validos_cargo','posicao','candidatos_com_voto','aptos','comparecimento']
with open(base/'votacao_deputados_mg_2026.csv','w',newline='') as f:
    w = csv.writer(f); w.writerow(cols)
    for cargo, C in d['cargos'].items():
        cands = sorted(C['candidatos'], key=lambda c: c['grupo']!='Parceiros')
        for c in cands:
            e = C['estado']
            w.writerow([cargo,c['grupo'],NOMES[c['nome']],c['numero'],c['partido'],SIT[c['situacao']],'Minas Gerais',c['votos_estado'],e['validos'],c['rank_estado'],e['n_candidatos'],e['aptos'],e['comparecimento']])
            for m in d['meta']['municipios']:
                mm = C['municipios'][m]; x = c['mun'][m]
                w.writerow([cargo,c['grupo'],NOMES[c['nome']],c['numero'],c['partido'],SIT[c['situacao']],m,x['votos'],mm['validos'],x['rank'] or '',mm['n_candidatos'],mm['aptos'],mm['comparecimento']])
