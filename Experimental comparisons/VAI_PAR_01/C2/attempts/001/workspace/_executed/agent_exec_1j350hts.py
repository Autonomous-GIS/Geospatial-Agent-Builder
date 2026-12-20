import pandas as pd, geopandas as gpd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('rows',len(df),'unique geoid',df.GEOID.nunique(),'missing per col',df.isna().sum().to_dict())
print('county examples',df[['state','county']].drop_duplicates().head(10).to_dict('records'))
sub=df[(df.state=='42')&(df.county=='027')].copy()
print('centre rows',len(sub),'geoid unique',sub.GEOID.nunique())
print(sub[['NAME','GEOID','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
g=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts')
ct=g[g.GEOID.astype(str).str.startswith('42027')]
print('geometry county tracts',len(ct),'unique geoid',ct.GEOID.nunique(),'crs',g.crs,'valid',g.geometry.is_valid.all())
print('county geoid differences csv-geom',sorted(set(sub.GEOID)-set(ct.GEOID)), 'geom-csv',sorted(set(ct.GEOID)-set(sub.GEOID)))
for c in ['total_population_est','poverty_universe_est','below_poverty_est']:
 print(c,'dtype',df[c].dtype,'min',df[c].min(),'max',df[c].max())
print('duplicates names',df[df.GEOID.duplicated(keep=False)].head().to_dict('records'))
