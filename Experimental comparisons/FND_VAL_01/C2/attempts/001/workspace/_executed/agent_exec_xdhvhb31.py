import os,pandas as pd, geopandas as gpd, numpy as np, json, pathlib
b=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(b,'acs_az.csv')); c=pd.read_csv(os.path.join(b,'county_population.csv')); g=gpd.read_file(os.path.join(b,'tracts_az.gpkg'))
# focal records
m=a[(a.state==4)&(a.county==13)].copy(); ce=c[(c.state_fips==4)&(c.county_fips==13)].copy(); tg=g[(g.STATEFP=='04')&(g.COUNTYFP=='013')].copy()
print('ACS focal rows',len(m),'unique GEOID',m.GEOID.nunique(),'sum',m.total_population_est.sum(),'null',m.total_population_est.isna().sum(),'negative',(m.total_population_est<0).sum())
print('County rows',ce.to_dict('records'))
print('geometry rows',len(tg),'unique geoid',tg.GEOID.nunique(),'valid',tg.geometry.is_valid.all(),'empty',tg.geometry.is_empty.sum(),'crs',tg.crs)
print('ACS GEOID range/dup',m.GEOID.min(),m.GEOID.max(),m.GEOID.duplicated().sum())
print('ACS name samples',m.NAME.head(2).tolist(),m.NAME.tail(2).tolist())
print('name unique',m.NAME.str.extract(r'; ([^;]+);')[0].value_counts().head())
# geoid joins formatted strings
m['GEOID_s']=m.GEOID.astype('string').str.zfill(11)
print('geometry matches acs',m.GEOID_s.isin(tg.GEOID).sum(),'acs only',m.loc[~m.GEOID_s.isin(tg.GEOID),'GEOID_s'].tolist()[:10], 'geom only', (~tg.GEOID.isin(m.GEOID_s)).sum())
print('acs data population summary',m.total_population_est.describe().to_dict())
print('gpkg all states counties',g[['STATEFP','COUNTYFP']].drop_duplicates().shape)
