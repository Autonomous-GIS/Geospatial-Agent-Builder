# Re-run a compact reproducible calculation and write requested deliverables.
import os, pathlib, math, json, warnings
import numpy as np, pandas as pd, geopandas as gpd, rasterio, shapely
from shapely.geometry import mapping
from rasterio.mask import mask
from scipy.stats import pearsonr, spearmanr
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
CODES=['04013','04005']; names={'04013':'Maricopa','04005':'Coconino'}; scales=[5000,20000]
counties=gpd.read_file(base/'counties.geojson'); ct=counties[counties.GEOID.isin(CODES)].to_crs('EPSG:5070')
geom={r.GEOID:r.geometry for _,r in ct.iterrows()}
roads=gpd.read_file(base/'roads_az.gpkg',layer='roads',columns=['LINEARID','RTTYP','MTFCC','county_geoid','geometry'])
roads=roads[roads.county_geoid.isin(CODES)].to_crs('EPSG:5070')
road_stats={}; gridroad={}; lc_stats={}; gridlc={}
for code in CODES:
 ss=roads[roads.county_geoid==code].copy()
 ss['geometry']=shapely.intersection(ss.geometry.array,geom[code])
 ss=ss[ss.geometry.notna() & ~ss.geometry.is_empty & (ss.geometry.length>0)].copy()
 L=np.asarray(ss.geometry.length); total=float(L.sum())
 # Raster area valid and developed at 30m pixel-center support, clipped to county.
 with rasterio.open(base/'landcover_az.tif') as ds:
  arr,tr=mask(ds,[mapping(geom[code])],crop=True,all_touched=False,nodata=0,filled=True,indexes=1)
  v=arr!=0; d=np.isin(arr,[21,22,23,24]); rr,cc=np.nonzero(v)
  xx=tr.c+(cc+.5)*tr.a+(rr+.5)*tr.b; yy=tr.f+(cc+.5)*tr.d+(rr+.5)*tr.e
 lc_stats[code]={'valid_pixels':int(v.sum()),'dev_pixels':int(d.sum()),'valid_km2':float(v.sum()*.0009),'dev_km2':float(d.sum()*.0009)}
 for scale in scales:
  p=pd.DataFrame({'ix':np.floor(xx/scale).astype('int64'),'iy':np.floor(yy/scale).astype('int64'),'valid_n':1,'dev_n':d[v].astype('int64')})
  gridlc[code,scale]=p.groupby(['ix','iy'],sort=False).agg(valid_n=('valid_n','sum'),dev_n=('dev_n','sum')).reset_index()
 # sample midpoint of equal subsegments <=15m; approximate underlying raster support
 n=np.maximum(1,np.ceil(L/15).astype('int64')); N=int(n.sum()); offsets=np.cumsum(n)-n
 rep=np.repeat(np.arange(len(ss)),n); pos=np.arange(N)-np.repeat(offsets,n)
 pts=shapely.line_interpolate_point(ss.geometry.array[rep],(pos+.5)*np.repeat(L/n,n))
 xy=shapely.get_coordinates(pts)
 with rasterio.open(base/'landcover_az.tif') as ds:
  inv=~ds.transform
  cols=np.floor(inv.a*xy[:,0]+inv.b*xy[:,1]+inv.c).astype(int)
  rows=np.floor(inv.d*xy[:,0]+inv.e*xy[:,1]+inv.f).astype(int)
  inside=(rows>=0)&(rows<ds.height)&(cols>=0)&(cols<ds.width)
  vals=np.zeros(N,dtype='uint8')
  # Use per-point raster sampling by contiguous unique row windows, avoiding a full raster load.
  for r0 in np.unique(rows[inside]//512):
   maskrow=inside & (rows//512==r0)
   rlo=int(r0*512); rhi=min(ds.height,rlo+512)
   block=ds.read(1,window=((rlo,rhi),(0,ds.width)))
   vals[maskrow]=block[rows[maskrow]-rlo,cols[maskrow]]
 w=np.repeat(L/n,n); valid=vals!=0; dev=np.isin(vals,[21,22,23,24])
 road_stats[code]={'features_clipped':len(ss),'total_m':total,'valid_m':float(w[valid].sum()),'dev_m':float(w[dev].sum()),'unknown_m':float(w[~valid].sum()),'n_samples':N}
 for scale in scales:
  df=pd.DataFrame({'ix':np.floor(xy[:,0]/scale).astype('int64'),'iy':np.floor(xy[:,1]/scale).astype('int64'),
   'road_valid_m':w*valid,'road_dev_m':w*dev,'road_unknown_m':w*(~valid)})
  gridroad[code,scale]=df.groupby(['ix','iy'],sort=False).sum().reset_index()
 print(names[code], 'roads km',total/1000,'dev-road share',w[dev].sum()/w[valid].sum(),'LC share',d.sum()/v.sum())

# Build county + grid-level sensitivity table. County metrics use same sampled road support.
rowsout=[]
for code in CODES:
 r=road_stats[code]; l=lc_stats[code]
 ls=l['dev_km2']/l['valid_km2']; rs=r['dev_m']/r['valid_m']
 county_common={'county':names[code],'geoid':code,'scale':'county','grid_size_km':np.nan,'units':'county aggregate','spatial_units':1,
  'mapped_road_length_km':r['total_m']/1000,'valid_classified_road_length_km':r['valid_m']/1000,'developed_class_road_length_km':r['dev_m']/1000,
  'unclassified_road_length_km':r['unknown_m']/1000,'road_length_in_developed_share':rs,
  'valid_land_area_km2':l['valid_km2'],'developed_land_area_km2':l['dev_km2'],'developed_land_area_share':ls,
  'road_density_km_per_valid_km2':(r['total_m']/1000)/l['valid_km2'],
  'developed_road_share_to_developed_land_share_ratio':rs/ls if ls else np.nan,
  'grid_pearson_r_road_density_vs_developed_land_share':np.nan,'grid_spearman_rho_road_density_vs_developed_land_share':np.nan}
 rowsout.append(county_common)
 for scale in scales:
  a=gridlc[code,scale].merge(gridroad[code,scale],on=['ix','iy'],how='left').fillna(0)
  a['valid_area_km2']=a.valid_n*.0009; a['dev_area_km2']=a.dev_n*.0009
  a['land_dev_share']=a.dev_n/a.valid_n
  a['road_density']=a.road_valid_m/1000/a.valid_area_km2
  # Combined subcounty numerators and denominators, classifiable road share excludes unknown
  validroad=a.road_valid_m.sum(); devroad=a.road_dev_m.sum(); allroad=a.road_valid_m.sum()+a.road_unknown_m.sum()
  totalarea=a.valid_area_km2.sum(); devarea=a.dev_area_km2.sum()
  pr=pearsonr(a.road_density,a.land_dev_share).statistic if len(a)>2 and a.road_density.std()>0 and a.land_dev_share.std()>0 else np.nan
  sr=spearmanr(a.road_density,a.land_dev_share).statistic if len(a)>2 else np.nan
  row={'county':names[code],'geoid':code,'scale':f'{scale//1000}-km grid','grid_size_km':scale/1000,'units':'county-clipped regular equal-area cells','spatial_units':len(a),
   'mapped_road_length_km':allroad/1000,'valid_classified_road_length_km':validroad/1000,'developed_class_road_length_km':devroad/1000,
   'unclassified_road_length_km':a.road_unknown_m.sum()/1000,'road_length_in_developed_share':devroad/validroad if validroad else np.nan,
   'valid_land_area_km2':totalarea,'developed_land_area_km2':devarea,'developed_land_area_share':devarea/totalarea,
   'road_density_km_per_valid_km2':allroad/1000/totalarea,
   'developed_road_share_to_developed_land_share_ratio':(devroad/validroad)/(devarea/totalarea) if validroad and devarea else np.nan,
   'grid_pearson_r_road_density_vs_developed_land_share':pr,'grid_spearman_rho_road_density_vs_developed_land_share':sr}
  rowsout.append(row)
out=pd.DataFrame(rowsout)
out.to_csv(ws/'road_development_sensitivity.csv',index=False,float_format='%.8g')
print(out[['county','scale','spatial_units','road_length_in_developed_share','developed_land_area_share','developed_road_share_to_developed_land_share_ratio','grid_pearson_r_road_density_vs_developed_land_share','grid_spearman_rho_road_density_vs_developed_land_share']].to_string(index=False))
