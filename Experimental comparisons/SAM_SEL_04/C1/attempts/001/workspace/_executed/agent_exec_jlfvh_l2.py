import geopandas as gpd, pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(p+'/tracts_pa.gpkg')
c=pd.read_csv(p+'/acs_pa.csv')
print(g.shape,g.crs,list(g.columns),g.geom_type.value_counts().to_dict())
print(g.head(3).drop(columns='geometry').to_string(index=False))
print(c.shape,list(c.columns)); print(c.head(5).to_string(index=False)); print(c.dtypes.to_string())