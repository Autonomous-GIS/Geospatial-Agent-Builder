import os, geopandas as gpd, rasterio, numpy as np, json
D=os.environ['AGENT_DATA_DIR']
for fn in ['counties.geojson','tracts_pa.gpkg']:
 v=gpd.read_file(os.path.join(D,fn)); print('\n',fn,'crs',v.crs,'n',len(v),'cols',list(v.columns))
 if fn.startswith('counties'):
  print(v.drop(columns='geometry').head().to_string(index=False)); print('properties Centre candidates'); print(v[v.astype(str).apply(lambda c:c.str.contains('Centre|CENTRE',case=False,na=False)).any(axis=1)].drop(columns='geometry').to_string(index=False))
 else:
  x=v[(v.STATEFP=='42')&(v.COUNTYFP=='027')]
  print('centre',len(x)); print(x[['GEOID','NAME','NAMELSAD','ALAND','AWATER']].head(10).to_string(index=False))
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as r:
 a=r.read(1)
 print('codes',[(int(c),int((a==c).sum())) for c in np.unique(a)])