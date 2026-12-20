import os,pandas as pd, json, rasterio
D=os.environ['AGENT_DATA_DIR']
p=os.path.join(D,'pm25_daily.csv')
df=pd.read_csv(p)
print(df.shape, df.columns.tolist()); print(df.head().to_string(index=False)); print(df.dtypes)
with open(os.path.join(D,'counties.geojson')) as f: g=json.load(f)
print('geo',g.keys(),len(g.get('features',[]))); print(g['features'][0].keys(),g['features'][0]['properties'])
r=rasterio.open(os.path.join(D,'landcover_wa.tif'))
print('raster',r.crs,r.bounds,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform)
print('tags',r.tags()); print('band tags',r.tags(1))