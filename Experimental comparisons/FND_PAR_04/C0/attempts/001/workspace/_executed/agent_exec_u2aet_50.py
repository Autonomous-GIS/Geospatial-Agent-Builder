import os, geopandas as gpd, rasterio, numpy as np, pandas as pd, shapely, time, math
from rasterio.features import geometry_window, geometry_mask
from rasterio.windows import transform as win_transform
from shapely import segmentize, get_coordinates
from scipy.stats import spearmanr
base=os.environ['AGENT_DATA_DIR']; work=os.environ['AGENT_WORKSPACE']; os.makedirs(work,exist_ok=True)
c=gpd.read_file(os.path.join(base,'counties.geojson')); c=c[c.GEOID.isin(['04013','04005'])].to_crs(5070).set_index('GEOID')
roads=gpd.read_file(os.path.join(base,'roads_az.gpkg'),where="county_geoid IN ('04013','04005')").to_crs(5070)
r= rasterio.open(os.path.join(base,'landcover_az.tif'))
print(c[['NAME']]); print('raster',r.transform)
# Pixel summaries for two grid sizes, via county-bounded window
rasters={}
for geoid,county in c.iterrows():
 win=geometry_window(r,[county.geometry.__geo_interface__], boundless=False)
 arr=r.read(1,window=win); tr=win_transform(win,r.transform)
 inside=geometry_mask([county.geometry.__geo_interface__],out_shape=arr.shape,transform=tr,invert=True,all_touched=False)
 valid=inside & (arr!=0)
 rr,cc=np.nonzero(valid)
 x=tr.c+(cc+.5)*tr.a; y=tr.f+(rr+.5)*tr.e
 dev=np.isin(arr[rr,cc],[21,22,23,24])
 dct={}
 for size in [2000,10000]:
  gx=np.floor(x/size).astype(np.int32); gy=np.floor(y/size).astype(np.int32)
  # unique ids county-specific; aggregate via pandas
  df=pd.DataFrame({'gx':gx,'gy':gy,'dev':dev.astype(np.int8)})
  agg=df.groupby(['gx','gy'],sort=False).agg(pixels=('dev','size'),developed_pixels=('dev','sum')).reset_index()
  agg['cell_id']=list(zip(agg.gx,agg.gy))
  dct[size]=agg
 rasters[geoid]=(int(valid.sum()),int(dev.sum()), dct)
 print(geoid,arr.shape,valid.sum(),dev.sum(), 'dev area km2',dev.sum()*.0009)
# road geometries, segmentize, turn successive coord segments into midpoint / lengths, tally each grid
road_segments={}
for geoid, county in c.iterrows():
 geom=roads.loc[roads.county_geoid==geoid,'geometry'].values
 geom=shapely.segmentize(geom, max_segment_length=100.0)
 coords, idx=get_coordinates(geom,return_index=True)
 same=idx[:-1]==idx[1:]
 a=coords[:-1][same]; b=coords[1:][same]
 lengths=np.hypot(b[:,0]-a[:,0],b[:,1]-a[:,1]); mids=(a+b)/2
 km_exact=float(roads.loc[roads.county_geoid==geoid].geometry.length.sum()/1000)
 summaries={}
 for size in [2000,10000]:
  gx=np.floor(mids[:,0]/size).astype(np.int32); gy=np.floor(mids[:,1]/size).astype(np.int32)
  df=pd.DataFrame({'gx':gx,'gy':gy,'road_m':lengths})
  agg=df.groupby(['gx','gy'],sort=False).road_m.sum().reset_index()
  agg['cell_id']=list(zip(agg.gx,agg.gy))
  summaries[size]=agg
 road_segments[geoid]=(km_exact,summaries)
 print('roads',geoid,len(geom),len(lengths),km_exact, lengths.sum()/1000)
