import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; c=pd.read_csv(os.path.join(D,'acs_pa.csv')); g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
print('shapes',c.shape,g.shape,'crs',g.crs)
print('dtypes',c.dtypes.to_dict()); print('geom null/empty/valid',g.geometry.isna().sum(),g.geometry.is_empty.sum(),g.geometry.is_valid.sum(),g.geometry.geom_type.value_counts().to_dict())
print('geoids duplicate', c.GEOID.duplicated().sum(),g.GEOID.duplicated().sum(),'unique',c.GEOID.nunique(),g.GEOID.nunique())
print('ranges',g.total_bounds); print('states',g.STATEFP.value_counts().to_dict(),'acs state',c.state.value_counts().to_dict()); print('invalid geoid format', c.GEOID.astype(str).str.fullmatch(r'42\d{9}').value_counts().to_dict())
print('join diff csv-only',len(set(c.GEOID.astype(str))-set(g.GEOID.astype(str))),'geo-only',len(set(g.GEOID.astype(str))-set(c.GEOID.astype(str))))
for col in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 s=c[col]; print(col,'null',s.isna().sum(),'min',s.min(),'max',s.max(),'neg',(s<0).sum())
print('below > universe',(c.below_poverty_est>c.poverty_universe_est).sum(),'poverty universe>population',(c.poverty_universe_est>c.total_population_est).sum())
print('metadata mismatch')
for f, t in [('state','STATEFP'),('county','COUNTYFP'),('tract','TRACTCE')]:
 x=c[f].astype(str).str.replace(r'\.0$','',regex=True).str.zfill({'state':2,'county':3,'tract':6}[f]); y=g[t].astype(str).str.zfill({'state':2,'county':3,'tract':6}[f]);
 z=pd.DataFrame({'geo':c.GEOID.astype(str),'x':x,'y':y}).merge(pd.DataFrame({'geo':g.GEOID.astype(str),'xgeo':y}),on='geo')
 print(f,'bad vs geoid', (c[f].astype(str).str.zfill({'state':2,'county':3,'tract':6}[f]) != c.GEOID.astype(str).str.slice({'state':0,'county':2,'tract':5}[f],{'state':2,'county':5,'tract':11}[f])).sum())
print('names examples',c.NAME.head(2).tolist());print('geom area min/max',g.geometry.area.min(),g.geometry.area.max())