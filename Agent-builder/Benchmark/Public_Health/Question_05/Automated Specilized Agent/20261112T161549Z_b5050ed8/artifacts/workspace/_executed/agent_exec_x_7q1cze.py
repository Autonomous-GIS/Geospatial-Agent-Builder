import os,json,pandas as pd,numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); dat=Path(os.environ['AGENT_DATA_DIR'])
p=pd.read_csv(dat/'places_nyc_tracts.csv',dtype={'tractfips':str})
s=pd.read_csv(dat/'svi_nyc_tracts.csv',dtype={'FIPS':str})
j=pd.read_csv(w/'nyc_asthma_svi_tract_join.csv',dtype={'tractfips':str,'FIPS':str})
a=json.loads((w/'nyc_asthma_svi_analysis.json').read_text())
state=json.loads((w/'skill_task_state.json').read_text())
print('files exist',[(f,(w/f).exists(),(w/f).stat().st_size if (w/f).exists() else None) for f in ['nyc_asthma_svi_tract_join.csv','nyc_asthma_svi_analysis.json','skill_task_state.json']])
print('shapes',p.shape,s.shape,j.shape,'unique keys',p.tractfips.nunique(),s.FIPS.nunique(),j.tractfips.nunique())
print('assert all P keys in S',set(p.tractfips).issubset(set(s.FIPS)),'unmatched count',len(set(p.tractfips)-set(s.FIPS)),'svionly',len(set(s.FIPS)-set(p.tractfips)))
# Recompute after replacing sentinel; compare key summary
sv=s.copy(); cols=['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4']; sv[cols]=sv[cols].replace(-999,np.nan)
t=p[['tractfips','casthma_crudeprev']].merge(sv[['FIPS']+cols],left_on='tractfips',right_on='FIPS',validate='one_to_one')
for c in cols:
 z=t[['casthma_crudeprev',c]].dropna()
 print(c,len(z),round(z.casthma_crudeprev.corr(z[c]),6),round(z.casthma_crudeprev.corr(z[c],method='spearman'),6))
print('missing after join',{c:int(t[c].isna().sum()) for c in cols})
print('JSON verified overall',a['metrics']['RPL_THEMES']['n'],a['metrics']['RPL_THEMES']['pearson_r'],a['metrics']['RPL_THEMES']['spearman_rho'])
print('state root keys',state.keys())