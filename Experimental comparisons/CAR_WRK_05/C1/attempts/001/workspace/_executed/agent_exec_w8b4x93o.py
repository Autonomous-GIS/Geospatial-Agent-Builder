import os, pandas as pd, json, rasterio
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
p=D/'pm25_daily.csv'
df=pd.read_csv(p,nrows=5)
print('columns',df.columns.tolist());print(df.to_string(index=False))
with open(D/'counties.geojson') as f: g=json.load(f)
print('geojson',g['type'],len(g.get('features',[])),g['features'][0]['properties'],g['features'][0]['geometry']['type'])
with rasterio.open(D/'landcover_wa.tif') as r:
 print('raster',r.crs,r.bounds,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform)
 print('tags',r.tags()); print('bandtags',r.tags(1))
