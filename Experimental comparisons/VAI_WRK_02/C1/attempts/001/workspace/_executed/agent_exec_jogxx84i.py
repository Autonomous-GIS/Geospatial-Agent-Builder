import os, rasterio, geopandas as gpd, numpy as np
base=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(base,'counties.geojson'))
print(g[['GEOID','NAME','STATEFP','COUNTYFP','CENSUSAREA']].to_string(index=False))
for fn in ['elevation_az.tif','landcover_az.tif']:
 with rasterio.open(os.path.join(base,fn)) as s:
  print('\n',fn,'mask flags',s.mask_flag_enums)
  vals=s.read(1,masked=True)
  print('masked count',np.ma.count_masked(vals),'valid',vals.count(),'total',vals.size,'unique sample',np.unique(vals.compressed())[:40])
  print('valid minmax',vals.min(),vals.max())