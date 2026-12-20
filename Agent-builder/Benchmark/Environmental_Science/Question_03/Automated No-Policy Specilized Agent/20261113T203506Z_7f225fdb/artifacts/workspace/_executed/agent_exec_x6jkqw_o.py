import os, json, pandas as pd, geopandas as gpd, rasterio, numpy as np
D=os.environ['AGENT_DATA_DIR']
for fn in ['pm25_2024_eligible_monitors.gpkg','epa_2024_training_sites.gpkg']:
 p=os.path.join(D,fn); x=gpd.read_file(p)
 print('\n',fn,'rows',len(x),'crs',x.crs,'bounds',x.total_bounds,'cols',list(x.columns))
 print(x.head(3).to_string())
 print(x.dtypes.to_string())
print('\nCSV')
print(pd.read_csv(os.path.join(D,'epa_2024_interpolation_methods.csv')).to_string(index=False))
p=os.path.join(D,'epa_2024_idw_8_neighbors.tif')
with rasterio.open(p) as r:
 print('\nraster',r.crs,r.bounds,r.res,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform)
 a=r.read(1,masked=True)
 print('masked stats',a.count(),float(a.min()),float(a.max()),float(a.mean()), np.percentile(a.compressed(),[1,5,25,50,75,95,99]))
 print('tags',r.tags(), 'band',r.tags(1))