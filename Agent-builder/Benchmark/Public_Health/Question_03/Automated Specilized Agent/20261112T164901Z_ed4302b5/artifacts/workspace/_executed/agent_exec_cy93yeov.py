import os,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str}); p=p[p.countyname.isin(['Bronx','Kings','Queens'])].copy(); p['borough']=p.countyname.replace({'Kings':'Brooklyn'})
ind=['isolation_crudeprev','foodstamp_crudeprev','foodinsecu_crudeprev','housinsecu_crudeprev','shututility_crudeprev','lacktrpt_crudeprev','emotionspt_crudeprev']
for c in ind: p[c]=pd.to_numeric(p[c],errors='coerce')
for b,g in p.groupby('borough',sort=False):
 print('\n',b)
 for c in ind:
  print(c.replace('_crudeprev',''), 'mean',round(g[c].mean(),2),'median',round(g[c].median(),2),'q25',round(g[c].quantile(.25),2),'q75',round(g[c].quantile(.75),2),'Spearman asthma',round(g[['casthma_crudeprev',c]].corr(method='spearman').iloc[0,1],3),'n',g[c].notna().sum())
