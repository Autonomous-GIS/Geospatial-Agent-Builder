import pandas as pd, os, rasterio
p=os.environ['AGENT_DATA_DIR']
for f in ['acs_pa.csv','county_population.csv']:
 d=pd.read_csv(os.path.join(p,f)); print('\n',f,d.shape,list(d.columns)); print(d.head(3).to_string(index=False))
with rasterio.open(os.path.join(p,'landcover_pa.tif')) as ds: print('\nraster',ds.crs,ds.transform,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.bounds,ds.res)
try:
 import fiona
 print('layers',fiona.listlayers(os.path.join(p,'tracts_pa.gpkg')))
 for l in fiona.listlayers(os.path.join(p,'tracts_pa.gpkg')):
  with fiona.open(os.path.join(p,'tracts_pa.gpkg'),layer=l) as x: print(l,len(x),x.schema,x.crs)
except Exception as e: print(e)