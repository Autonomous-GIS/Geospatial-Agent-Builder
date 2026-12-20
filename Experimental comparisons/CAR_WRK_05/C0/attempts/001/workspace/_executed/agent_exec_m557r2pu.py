import os, pandas as pd, json, rasterio
root=os.environ['AGENT_DATA_DIR']
p=os.path.join(root,'pm25_daily.csv'); df=pd.read_csv(p); print(df.shape); print(df.head().to_string()); print(df.dtypes)
print('geojson size',os.path.getsize(os.path.join(root,'counties.geojson')))
with rasterio.open(os.path.join(root,'landcover_wa.tif')) as r: print(r.crs,r.bounds,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform); print(r.tags())