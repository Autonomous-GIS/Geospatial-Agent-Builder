import os, pandas as pd
root=os.environ['AGENT_DATA_DIR']
f=os.path.join(root,'acs_pa.csv'); print(os.path.getsize(f)); df=pd.read_csv(f,nrows=5); print(df.columns.tolist()); print(df.to_string(index=False))
import geopandas as gpd
p=os.path.join(root,'tracts_pa.gpkg'); print(gpd.list_layers(p)); g=gpd.read_file(p,rows=3); print(g.crs, g.columns.tolist()); print(g.drop(columns='geometry').to_string(index=False))
import rasterio
r=rasterio.open(os.path.join(root,'landcover_pa.tif')); print(r.width,r.height,r.count,r.crs,r.transform,r.nodata,r.dtypes); print(r.bounds); print(r.read(1,window=((0,3),(0,4))))