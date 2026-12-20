import os, pandas as pd, geopandas as gpd, json
D=os.environ['AGENT_DATA_DIR']
for f in ['roads_wa.gpkg','tracts_wa.gpkg']:
 g=gpd.read_file(os.path.join(D,f)); print('\n',f,len(g),g.crs,g.geom_type.value_counts().to_dict(),g.columns.tolist()); print(g.head(2).drop(columns='geometry').to_dict('records'))
for f in ['hospitals.csv','acs_wa.csv','county_population.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False))
print('\ncounties')
g=gpd.read_file(os.path.join(D,'counties.geojson'));print(len(g),g.crs,g.columns.tolist(),g.head(2).drop(columns='geometry').to_dict('records'))