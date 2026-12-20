import os, pathlib, time, math, json, warnings
import numpy as np, pandas as pd, geopandas as gpd, rasterio, shapely
from shapely.geometry import mapping
from shapely import intersection, line_interpolate_point
from rasterio.mask import mask
from scipy.stats import pearsonr, spearmanr

base=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
counties=gpd.read_file(base/'counties.geojson')
target=counties[counties.GEOID.isin(['04013','04005'])].copy().to_crs('EPSG:5070')
# Inputs and geometry QC
roads=gpd.read_file(base/'roads_az.gpkg',layer='roads',columns=['LINEARID','RTTYP','MTFCC','county_geoid','geometry'])
roads=roads[roads.county_geoid.isin(['04013','04005'])].copy()
print('selected features',roads.groupby('county_geoid').size().to_dict(),'duplicate IDs',roads.LINEARID.duplicated().sum())
print('geometry types',roads.geom_type.value_counts().to_dict(),'invalid',(~roads.geometry.is_valid).sum(),'empty',roads.geometry.is_empty.sum())
# projection then clip geometry to actual county polygon, avoid county geoid spatial boundary artifacts
roads=roads.to_crs('EPSG:5070')
projcounty={r.GEOID:r.geometry for _,r in target.iterrows()}
records=[]
for code in ['04013','04005']:
 sub=roads[roads.county_geoid==code].copy()
 clip=shapely.intersection(sub.geometry.array,projcounty[code])
 sub['geometry']=clip
 sub=sub[~sub.geometry.is_empty & sub.geometry.notna() & (sub.geometry.length>0)].copy()
 records.append(sub)
roads2=pd.concat(records,ignore_index=True)
roads2=gpd.GeoDataFrame(roads2,geometry='geometry',crs='EPSG:5070')
roads2['length_m']=roads2.geometry.length
print('clipped features',roads2.groupby('county_geoid').size().to_dict(),'length km',roads2.groupby('county_geoid').length_m.sum().div(1000).round(2).to_dict())

# landcover pixel counts at pixel centers within each county; grid assigned in equal-area CRS
lc_by_county={}; pixel=30.; pixelarea=900.
with rasterio.open(base/'landcover_az.tif') as ds:
 print('raster',ds.crs,ds.res,ds.nodata,ds.bounds)
 for code in ['04013','04005']:
  geom=projcounty[code]
  arr,trans=mask(ds,[mapping(geom)],crop=True,all_touched=False,nodata=0,filled=True,indexes=1)
  valid=arr!=0
  dev=np.isin(arr,[21,22,23,24])
  rr,cc=np.nonzero(valid)
  xs=trans.c+(cc+0.5)*trans.a+(rr+0.5)*trans.b
  ys=trans.f+(cc+0.5)*trans.d+(rr+0.5)*trans.e
  # Aggregate valid/developed 30m pixels to 5/20km county-clipped grid cells
  d={}
  for scale in [5000,20000]:
   ix=np.floor(xs/scale).astype(np.int64); iy=np.floor(ys/scale).astype(np.int64)
   keys=pd.MultiIndex.from_arrays([ix,iy],names=['ix','iy'])
   pixdf=pd.DataFrame({'ix':ix,'iy':iy,'dev':dev[valid].astype(np.int8)})
   z=pixdf.groupby(['ix','iy'],sort=False).agg(valid_pixels=('dev','size'),dev_pixels=('dev','sum')).reset_index()
   z['valid_area_km2']=z.valid_pixels*pixelarea/1e6
   z['developed_area_km2']=z.dev_pixels*pixelarea/1e6
   z['developed_area_share']=z.dev_pixels/z.valid_pixels
   d[scale]=z
  lc_by_county[code]={'total_valid_pixels':int(valid.sum()),'developed_pixels':int(dev.sum()),'scales':d}
  print(code,'LC valid km2',valid.sum()*pixelarea/1e6,'developed km2',dev.sum()*pixelarea/1e6,'share',dev.sum()/valid.sum(),'grid counts',{k:len(v) for k,v in d.items()})

# Sample line-centerline class at intervals <= 15 m. Assign each subinterval equal length.
step=15.0
sample_results={}
for code in ['04013','04005']:
 sub=roads2[roads2.county_geoid==code]
 geoms=sub.geometry.array
 lens=np.asarray(sub.length_m)
 n=np.maximum(1,np.ceil(lens/step).astype(np.int64))
 offsets=np.cumsum(n)-n
 counts=int(n.sum()); print('sampling',code,'npoints',counts)
 idx=np.repeat(np.arange(len(geoms)),n)
 # midpoint distances per feature
 starts=np.repeat(offsets,n)
 local=np.arange(counts)-starts
 dist=(local+0.5)*np.repeat(lens/n,n)
 pts=shapely.line_interpolate_point(geoms[idx],dist)
 xy=shapely.get_coordinates(pts)
 # Raster index via inverse affine, nearest cell containing point
 with rasterio.open(base/'landcover_az.tif') as ds:
  inv=~ds.transform
  cols=np.floor(inv.a*xy[:,0]+inv.b*xy[:,1]+inv.c).astype(np.int64)
  rows=np.floor(inv.d*xy[:,0]+inv.e*xy[:,1]+inv.f).astype(np.int64)
  inside=(rows>=0)&(rows<ds.height)&(cols>=0)&(cols<ds.width)
  vals=np.zeros(counts,dtype=np.uint8)
  vals[inside]=ds.read(1,window=None)[rows[inside],cols[inside]]
  # sum raster reads repeatedly? full raster read once above.
 weights=np.repeat(lens/n,n)
 valid=vals!=0; developed=np.isin(vals,[21,22,23,24])
 # catch county boundary and nodata; class by equal line segments
 total_line=float(lens.sum()); valid_len=float(weights[valid].sum()); developed_len=float(weights[developed].sum())
 print(code,'length total/valid/developed km',total_line/1000,valid_len/1000,developed_len/1000,'unclassified km',(total_line-valid_len)/1000)
 # aggregate roads by 5 and 20 km grid sample intervals
 grids={}
 for scale in [5000,20000]:
  ix=np.floor(xy[:,0]/scale).astype(np.int64); iy=np.floor(xy[:,1]/scale).astype(np.int64)
  df=pd.DataFrame({'ix':ix,'iy':iy,'road_total_m':weights*valid,'road_dev_m':weights*developed,'road_unclassified_m':weights*(~valid)})
  g=df.groupby(['ix','iy'],sort=False).sum().reset_index()
  grids[scale]=g
 sample_results[code]={'total_length_m':total_line,'valid_length_m':valid_len,'developed_length_m':developed_len,'unknown_length_m':total_line-valid_len,'class_values':pd.Series(vals[valid]).value_counts().to_dict(),'scales':grids}
