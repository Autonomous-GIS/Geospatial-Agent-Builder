import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg')
import fiona
print(fiona.listlayers(p))
for l in fiona.listlayers(p):
 x=gpd.read_file(p,layer=l,rows=3);print(l,x.crs,x.columns.tolist(),x.head(2).to_string())
csv=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv')
df=pd.read_csv(csv,nrows=5);print(df.columns.tolist());print(df.to_string(index=False))