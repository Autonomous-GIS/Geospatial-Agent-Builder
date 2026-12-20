import os, pandas as pd, json, glob
base=os.environ['AGENT_DATA_DIR'];
for f in glob.glob(base+'/*'):
 print('\n',os.path.basename(f),os.path.getsize(f))
 if f.endswith('.csv'):
  df=pd.read_csv(f); print(df.shape,df.dtypes.to_dict()); print(df.head().to_string()); print(df.tail().to_string())
try:
 import geopandas as gpd
 for f in glob.glob(base+'/*.gpkg'):
  print('\nGPKG',os.path.basename(f),gpd.list_layers(f))
  for l in gpd.list_layers(f).name:
   x=gpd.read_file(f,layer=l); print(l,x.shape,x.crs,x.geom_type.value_counts().to_dict(),x.columns.tolist()); print(x.head().to_string(max_cols=20))
except Exception as e: print('GPD ERR',repr(e))
try:
 import rasterio
 f=glob.glob(base+'/*.tif')[0]
 with rasterio.open(f) as src: print('\nRASTER',src.profile, 'bounds',src.bounds)
except Exception as e: print('RASTER ERR',repr(e))