import pandas as pd, json, sys, unicodedata
votos_csv, det_csv, out = sys.argv[1:4]
def norm(s): return unicodedata.normalize('NFKD', str(s)).encode('ascii','ignore').decode().upper().strip()
MUN = ['Viçosa','Teixeiras','Esmeraldas','São José da Varginha','Florestal','Pará de Minas','Papagaios','Caetanópolis','Paraopeba','Pequi','Fortuna de Minas','Maravilhas','Conceição do Mato Dentro','Dom Joaquim','Serro','Mariana','Araponga','Ervália','Muriaé']
CANDS = {  # SQ_CANDIDATO -> (grupo)
 130002535363:'Parceiros',130002535279:'Parceiros',130002535303:'Parceiros',130002535315:'Parceiros',
 130002539490:'Potenciais',130002535347:'Potenciais',130002535320:'Potenciais',130002535319:'Potenciais',
 130002535276:'Potenciais',130002539728:'Potenciais',130002535334:'Potenciais',130002535371:'Potenciais'}
v = pd.read_csv(votos_csv, sep=';', encoding='latin1', usecols=['CD_MUNICIPIO','NM_MUNICIPIO','DS_CARGO','SQ_CANDIDATO','NR_CANDIDATO','NM_URNA_CANDIDATO','SG_PARTIDO','SG_FEDERACAO','DS_SIT_TOT_TURNO','QT_VOTOS_NOMINAIS_VALIDOS'])
v = v[v.DS_CARGO.isin(['Deputado Estadual','Deputado Federal'])]
d = pd.read_csv(det_csv, sep=';', encoding='latin1')
d = d[d.DS_CARGO.isin(['Deputado Estadual','Deputado Federal'])]
d['K']=d.NM_MUNICIPIO.map(norm); v['K']=v.NM_MUNICIPIO.map(norm)
keys = {norm(m):m for m in MUN}
missing = set(keys)-set(d.K); assert not missing, missing
# candidate x municipality
cm = v.groupby(['DS_CARGO','K','SQ_CANDIDATO'])['QT_VOTOS_NOMINAIS_VALIDOS'].sum().reset_index()
cm['rank'] = cm.groupby(['DS_CARGO','K'])['QT_VOTOS_NOMINAIS_VALIDOS'].rank(ascending=False, method='min').astype(int)
ncand = cm[cm.QT_VOTOS_NOMINAIS_VALIDOS>0].groupby(['DS_CARGO','K']).size()
tot = v.groupby(['DS_CARGO','SQ_CANDIDATO'])['QT_VOTOS_NOMINAIS_VALIDOS'].sum().reset_index()
tot['rank'] = tot.groupby('DS_CARGO')['QT_VOTOS_NOMINAIS_VALIDOS'].rank(ascending=False, method='min').astype(int)
dm = d.groupby(['DS_CARGO','K'])[['QT_APTOS','QT_COMPARECIMENTO','QT_TOTAL_VOTOS_VALIDOS','QT_VOTOS_NOMINAIS_VALIDOS','QT_TOTAL_VOTOS_LEG_VALIDOS','QT_VOTOS_BRANCOS','QT_TOTAL_VOTOS_NULOS']].sum()
ds = d.groupby('DS_CARGO')[['QT_APTOS','QT_COMPARECIMENTO','QT_TOTAL_VOTOS_VALIDOS','QT_VOTOS_NOMINAIS_VALIDOS']].sum()
# consistency check: sum of nominal votes in candidate file == nominal valid in detail file
chk = v.groupby('DS_CARGO')['QT_VOTOS_NOMINAIS_VALIDOS'].sum()
for c in chk.index: print(c, 'nominais(cand)=',chk[c],'nominais(detalhe)=',ds.loc[c,'QT_VOTOS_NOMINAIS_VALIDOS'], 'validos=',ds.loc[c,'QT_TOTAL_VOTOS_VALIDOS'])
info = v.drop_duplicates('SQ_CANDIDATO').set_index('SQ_CANDIDATO')
data = {'meta':{'fonte':'TSE – Portal de Dados Abertos: votacao_candidato_munzona_2026 e detalhe_votacao_munzona_2026 (arquivos gerados em 28/11/2026)','eleicao':'Eleições Gerais 2026 – 1º turno – 04/10/2026','municipios':MUN},'cargos':{}}
for cargo in ['Deputado Estadual','Deputado Federal']:
  ncands_state = int((tot[tot.DS_CARGO==cargo].QT_VOTOS_NOMINAIS_VALIDOS>0).sum())
  C = {'estado':{'aptos':int(ds.loc[cargo,'QT_APTOS']),'comparecimento':int(ds.loc[cargo,'QT_COMPARECIMENTO']),'validos':int(ds.loc[cargo,'QT_TOTAL_VOTOS_VALIDOS']),'n_candidatos':ncands_state},'municipios':{},'candidatos':[]}
  for k,m in keys.items():
    r = dm.loc[(cargo,k)]
    C['municipios'][m] = {'aptos':int(r.QT_APTOS),'comparecimento':int(r.QT_COMPARECIMENTO),'validos':int(r.QT_TOTAL_VOTOS_VALIDOS),'nominais':int(r.QT_VOTOS_NOMINAIS_VALIDOS),'legenda':int(r.QT_TOTAL_VOTOS_LEG_VALIDOS),'brancos':int(r.QT_VOTOS_BRANCOS),'nulos':int(r.QT_TOTAL_VOTOS_NULOS),'n_candidatos':int(ncand.get((cargo,k),0))}
  for sq,g in CANDS.items():
    if info.loc[sq,'DS_CARGO']!=cargo: continue
    t = tot[(tot.DS_CARGO==cargo)&(tot.SQ_CANDIDATO==sq)].iloc[0]
    cand = {'nome':info.loc[sq,'NM_URNA_CANDIDATO'],'numero':int(info.loc[sq,'NR_CANDIDATO']),'partido':info.loc[sq,'SG_PARTIDO'],'federacao':str(info.loc[sq,'SG_FEDERACAO']),'situacao':info.loc[sq,'DS_SIT_TOT_TURNO'],'grupo':g,
            'votos_estado':int(t.QT_VOTOS_NOMINAIS_VALIDOS),'rank_estado':int(t['rank']),'mun':{}}
    for k,m in keys.items():
      x = cm[(cm.DS_CARGO==cargo)&(cm.K==k)&(cm.SQ_CANDIDATO==sq)]
      vv = int(x.QT_VOTOS_NOMINAIS_VALIDOS.iloc[0]) if len(x) else 0
      rk = int(x['rank'].iloc[0]) if len(x) else None
      cand['mun'][m] = {'votos':vv,'rank':rk}
    C['candidatos'].append(cand)
  data['cargos'][cargo]=C
json.dump(data, open(out,'w'), ensure_ascii=False, indent=1)
for cargo,C in data['cargos'].items():
  print(cargo, C['estado'])
  for c in C['candidatos']: print(' ',c['nome'],c['partido'],c['votos_estado'],c['rank_estado'],c['situacao'], sum(z['votos'] for z in c['mun'].values()))
