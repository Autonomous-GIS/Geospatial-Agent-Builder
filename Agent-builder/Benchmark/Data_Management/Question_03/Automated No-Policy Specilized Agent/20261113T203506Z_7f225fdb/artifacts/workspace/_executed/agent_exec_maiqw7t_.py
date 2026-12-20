import importlib.util, os, sqlite3, pandas as pd, json, numpy as np
from pathlib import Path
c=Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv'; g=Path(os.environ['AGENT_DATA_DIR'])/'nta_brooklyn.gpkg'
print('deps', {x:bool(importlib.util.find_spec(x)) for x in ['geopandas','shapely','pyogrio','fiona','pyproj']})
df=pd.read_csv(c,low_memory=False)
print('shape',df.shape)
print('unique uid',df.uid.nunique(),'duplicates uid',df.uid.duplicated().sum(),'duplicated rows',df.duplicated().sum())
print('boro',df.boro.value_counts(dropna=False).to_dict(),'borocode',df.borocode.value_counts().to_dict())
print('geometry null',df.geometry.isna().sum(),'empty strings',df.geometry.eq('').sum())
print('facility types top',df.facgroup.value_counts(dropna=False).head(15).to_dict())
print('categorical missing',df.isna().sum().sort_values(ascending=False).head(12).to_dict())
print('latlon ranges',df.latitude.min(),df.latitude.max(),df.longitude.min(),df.longitude.max())
print('capacity',df.capacity.describe().to_dict(),'negative',int((df.capacity<0).sum()))
print('nta2010 null',df.nta2010.isna().sum(),'nta2020 null',df.nta2020.isna().sum())
con=sqlite3.connect(g)
print('gpkg feature count',pd.read_sql_query('select count(*) n from nta_brooklyn',con).iloc[0,0])
print('NTA columns',pd.read_sql_query('pragma table_info(nta_brooklyn)',con)[['name','type']].values.tolist())
print('app metadata',pd.read_sql_query('select * from gpkg_contents',con).to_dict('records'))
