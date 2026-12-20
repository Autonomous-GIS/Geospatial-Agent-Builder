import os, pandas as pd, geopandas as gpd
b=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(b+'/hospitals.csv'); c=gpd.read_file(b+'/counties.geojson'); t=gpd.read_file(b+'/tracts_pa.gpkg')
print('h dims',h.shape,'state',h.state.value_counts(dropna=False).head(10).to_dict()); print('PA',h[h.state=='PA'].shape); print(h[h.state=='PA'].groupby(['county','type','status']).size().sort_values(ascending=False).head(35).to_string())
print('county cols',c.columns.tolist(), 'crs',c.crs,'n',len(c)); print(c[c.NAME.str.contains('Centre',case=False,na=False)][['id','STATEFP','COUNTYFP','NAME']].to_string(index=False))
print('tract dims',t.shape,'cols',t.columns.tolist(),'crs',t.crs,'types',t.geom_type.value_counts().to_dict()); print(t.drop(columns='geometry').head().to_string(index=False))