import os,pathlib,pandas as pd,json,rasterio
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
p=D/'pm25_daily.csv'
df=pd.read_csv(p,nrows=8)
print(df.to_string(index=False)); print('\n dtypes',df.dtypes.to_dict())
with rasterio.open(D/'landcover_wa.tif') as ds:
 print('raster',ds.crs,ds.bounds,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.transform)
with open(D/'counties.geojson') as f: g=json.load(f)
print('geojson keys',g.keys(), 'features',len(g['features']))
print(g['features'][0].keys(),g['features'][0]['properties'])