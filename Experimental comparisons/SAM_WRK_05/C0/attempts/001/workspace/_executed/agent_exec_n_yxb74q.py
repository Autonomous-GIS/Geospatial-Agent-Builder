import geopandas as gpd,pandas as pd,os,numpy as np
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/tracts_az.gpkg'); a=pd.read_csv(D+'/acs_az.csv'); h=pd.read_csv(D+'/hospitals.csv')
print('ACS n',len(a),'fips formats',a.GEOID.dtype,'unique',a.GEOID.nunique()); print('hosp statuses',h.status.value_counts(dropna=False).to_dict()); print('open',len(h[h.status.astype(str).str.upper()=='OPEN']));
p=g[g.COUNTYFP=='021'].copy(); print('pinal n',len(p),p.GEOID.head().tolist());
a['GEOID']=a.GEOID.astype(str).str.zfill(11); p['GEOID']=p.GEOID.astype(str); m=p.merge(a,on='GEOID',how='left'); print('join',len(m),m.below_poverty_est.notna().sum());
m['rate']=m.below_poverty_est/m.poverty_universe_est
print('rate quantiles',m.rate.quantile([.5,.6,.67,.75,.8,.9]).to_dict()); print('missing',m[['total_population_est','poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print(h[h.status.astype(str).str.upper()=='OPEN'].groupby('county').size().to_dict())