import pandas as pd, geopandas as gpd, pathlib, os, json
b=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(b/'acs_fl.csv', nrows=5)
print('csv cols', list(df.columns)); print(df.to_string(index=False))
g=gpd.read_file(b/'counties.geojson'); print('\ncounty columns',g.columns.tolist(), 'rows',len(g),'crs',g.crs); print(g.drop(columns='geometry').head().to_string(index=False))
print('tract layers',gpd.list_layers(b/'tracts_fl.gpkg'))
