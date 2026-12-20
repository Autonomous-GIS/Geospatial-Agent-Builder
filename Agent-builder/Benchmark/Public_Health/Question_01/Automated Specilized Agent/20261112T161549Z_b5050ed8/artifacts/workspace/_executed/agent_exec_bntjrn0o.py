import pandas as pd, geopandas as gpd, os, json, re
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'places_nyc_tracts.csv')
print('shape',df.shape,'tract unique',df.tractfips.nunique(),'county',df.groupby('countyname').agg(n=('tractfips','nunique'),pop=('totalpopulation','sum'),adults=('totalpop18plus','sum'),val=('casthma_crudeprev','mean'),min=('casthma_crudeprev','min'),max=('casthma_crudeprev','max'),missing=('casthma_crudeprev',lambda x:x.isna().sum())).to_string())
print('\nTop sorted')
cols=['countyname','countyfips','tractfips','totalpopulation','totalpop18plus','casthma_crudeprev','casthma_crude95ci','geolocation']
print(df.sort_values('casthma_crudeprev',ascending=False)[cols].head(20).to_string(index=False))
print('\nquantiles',df.casthma_crudeprev.describe(percentiles=[.5,.9,.95,.99]).to_string())
print('\nGeo unique examples',df.geolocation.head(3).tolist())
print('\nGPKG layers')
gp=D/'places_tracts_brooklyn.gpkg'; print(gpd.list_layers(gp))
g=gpd.read_file(gp); print('geom shape/crs',g.shape,g.crs,'columns',g.columns.tolist());print(g.head(2).drop(columns='geometry').to_string(index=False))
