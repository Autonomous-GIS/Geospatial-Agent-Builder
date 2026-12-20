import os,json, rasterio, numpy as np
from rasterio.warp import transform_geom
D=os.environ['AGENT_DATA_DIR']; g=json.load(open(os.path.join(D,'counties.geojson')))
king=[ft for ft in g['features'] if ft['properties']['GEOID']=='53033'][0]
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 geom=transform_geom('EPSG:4326',r.crs,king['geometry'])
 from rasterio.features import geometry_mask
 mask=geometry_mask([geom],out_shape=(r.height,r.width),transform=r.transform,invert=True)
 vals=r.read(1,masked=False)[mask]
 print('county raster counts', dict(zip(*np.unique(vals,return_counts=True))))
 print('King transformed',geom['coordinates'][0][0][:2])
 # monitor sample vals via transform
 import pandas as pd
 from rasterio.warp import transform as tr
 df=pd.read_csv(os.path.join(D,'pm25_daily.csv'))
 sites=df[(df.state_fips==53)&(df.county_fips==33)].drop_duplicates(['site_num','latitude','longitude'])
 for _,s in sites.iterrows():
  xx,yy=tr('EPSG:4326',r.crs,[s.longitude],[s.latitude]); z=list(r.sample([(xx[0],yy[0])]))[0][0]
  print(s.site_num,s.latitude,s.longitude,xx[0],yy[0],z)
