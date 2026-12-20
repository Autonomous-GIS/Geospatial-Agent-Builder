import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_pa.csv']:
 d=pd.read_csv(os.path.join(p,f)); print('\n',f,d.shape,d.columns.tolist()); print(d.head(5).to_string(index=False))
for f in ['counties.geojson','tracts_pa.gpkg']:
 d=gpd.read_file(os.path.join(p,f)); print('\n',f,d.shape,d.crs,d.columns.tolist()); print(d.drop(columns='geometry').head(3).to_string(index=False)); print(d.geometry.geom_type.value_counts().to_dict())