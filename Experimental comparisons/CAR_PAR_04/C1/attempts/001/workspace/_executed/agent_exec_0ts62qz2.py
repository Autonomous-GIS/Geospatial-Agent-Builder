import pandas as pd, geopandas as gpd, os, json
r=os.environ['AGENT_DATA_DIR']
pd.set_option('display.max_columns',None)
d=pd.read_csv(os.path.join(r,'hospitals.csv'))
print(d.shape); print(d.dtypes); print(d.head(8).to_string())
g=gpd.read_file(os.path.join(r,'counties.geojson'))
print('geo',g.shape,g.crs,list(g.columns)); print(g.head(2).to_string())