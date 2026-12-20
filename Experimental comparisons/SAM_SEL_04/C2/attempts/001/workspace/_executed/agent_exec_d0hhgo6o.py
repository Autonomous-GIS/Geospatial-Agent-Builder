import geopandas as gpd, pandas as pd, os, pathlib, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
csv=root/'acs_pa.csv'; gp=root/'tracts_pa.gpkg'
df=pd.read_csv(csv,dtype=str)
print('CSV shape',df.shape,'columns',list(df.columns)); print(df.head(3).to_string(index=False))
import fiona
print('layers',fiona.listlayers(gp))
for l in fiona.listlayers(gp):
 g=gpd.read_file(gp,layer=l,rows=3)
 print('layer',l,'crs',g.crs,'cols',list(g.columns),'types',g.geom_type.tolist());print(g.drop(columns='geometry').to_string(index=False))
