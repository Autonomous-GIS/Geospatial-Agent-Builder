import os,numpy as np,pandas as pd,geopandas as gpd,rasterio
from pathlib import Path
from rasterio.mask import mask
from rasterio.features import geometry_mask
from shapely.geometry import box
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
tp=W/'tract_accounts.csv'; cp=W/'county_reconciliation.csv'
tout=pd.read_csv(tp,dtype={'tract_geoid':str,'county_fips':str}); cout=pd.read_csv(cp,dtype={'county_geoid':str})
tg=gpd.read_file(D/'tracts_pa.gpkg'); cg=gpd.read_file(D/'counties.geojson')
tg['GEOID']=tg.GEOID.astype(str).str.zfill(11); cg['GEOID']=cg.GEOID.astype(str).str.zfill(5)
pa=cg[cg.STATEFP.astype(str).str.zfill(2)=='42'].copy()
with rasterio.open(D/'landcover_pa.tif') as r:
 tg=tg.to_crs(r.crs); pa=pa.to_crs(r.crs); bbox=box(r.bounds.left,r.bounds.bottom,r.bounds.right,r.bounds.top)
 def cellstats(g):
  a,trans=mask(r,[g],crop=True,all_touched=False,filled=False); dat=a[0].data
  inside=geometry_mask([g],out_shape=dat.shape,transform=trans,invert=True,all_touched=False)
  n=int(inside.sum()); nod=int((inside & (dat==r.nodata)).sum())
  return n,nod,n-nod
 trstats=np.asarray([cellstats(g) for g in tg.geometry]); costats=np.asarray([cellstats(g) for g in pa.geometry])
 print('outside areas km2 tracts/county',sum(g.difference(bbox).area for g in tg.geometry)/1e6,sum(g.difference(bbox).area for g in pa.geometry)/1e6)
 assert np.array_equal(trstats[:,2],tout.raster_pixel_count.to_numpy(dtype='int64'))
 assert np.array_equal(costats[:,2],cout.direct_county_raster_pixel_count.to_numpy(dtype='int64'))
# Populate tract output by key order from geometry input
maptr=pd.DataFrame({'tract_geoid':tg.GEOID.to_numpy(),'geometry_center_pixel_count':trstats[:,0],'raster_nodata_pixel_count':trstats[:,1]})
tout=tout.merge(maptr,on='tract_geoid',how='left',validate='one_to_one')
tout['raster_valid_coverage_pct']=100*tout.raster_pixel_count/tout.geometry_center_pixel_count
# county direct, and summed by tract GEOID prefix
mapco=pd.DataFrame({'county_geoid':pa.GEOID.to_numpy(),'direct_county_center_pixel_count':costats[:,0],'direct_county_nodata_pixel_count':costats[:,1]})
trsum=tout.assign(county_geoid=tout.tract_geoid.str[:5]).groupby('county_geoid',as_index=False).agg(tract_center_pixel_count_sum=('geometry_center_pixel_count','sum'),tract_nodata_pixel_count_sum=('raster_nodata_pixel_count','sum'),tract_valid_pixel_count_sum=('raster_pixel_count','sum'))
cout=cout.drop(columns=[x for x in ['direct_county_center_pixel_count','direct_county_nodata_pixel_count','direct_county_valid_coverage_pct','tract_center_pixel_count_sum','tract_nodata_pixel_count_sum','tract_valid_coverage_pct_sum'] if x in cout.columns])
cout=cout.merge(mapco,on='county_geoid',validate='one_to_one').merge(trsum,on='county_geoid',validate='one_to_one')
cout['direct_county_valid_coverage_pct']=100*cout.direct_county_raster_pixel_count/cout.direct_county_center_pixel_count
cout['tract_valid_coverage_pct_sum']=100*cout.tract_valid_pixel_count_sum/cout.tract_center_pixel_count_sum
assert int(tout.geometry_center_pixel_count.sum())==132532330 and int(tout.raster_nodata_pixel_count.sum())==9765
assert int(cout.direct_county_center_pixel_count.sum())==130433258 and int(cout.direct_county_nodata_pixel_count.sum())==138679
# Write stable ordered files
base_t=['tract_geoid','county_fips','STATEFP','COUNTYFP','TRACTCE','tract_name','tract_population_est','developed_pixel_count','developed_area_km2','developed_area_acres','geometry_center_pixel_count','raster_pixel_count','raster_nodata_pixel_count','raster_valid_coverage_pct','ALAND','AWATER']
tout[base_t].sort_values('tract_geoid').to_csv(tp,index=False,float_format='%.6f')
base_c=['county_geoid','county_name','county_name_geometry','tract_count','tract_population_sum','independent_county_population_2024','tract_minus_county_population','population_difference_pct_of_county','direct_county_developed_pixel_count','direct_developed_area_km2','direct_developed_area_acres','tract_developed_pixel_count','tract_developed_area_km2','tract_developed_area_acres','tract_minus_direct_developed_pixels','developed_difference_km2','developed_difference_pct_of_direct','direct_county_center_pixel_count','direct_county_raster_pixel_count','direct_county_nodata_pixel_count','direct_county_valid_coverage_pct','tract_center_pixel_count_sum','tract_raster_pixel_count','tract_nodata_pixel_count_sum','tract_valid_coverage_pct_sum','tract_union_area_km2','county_geometry_area_km2','tract_outside_county_km2','county_uncovered_by_tracts_km2','symmetric_difference_km2','overlap_excess_pixels','tract_only_outside_county_developed_pixels','county_only_uncovered_developed_pixels','tract_union_minus_county_developed_pixels','tract_union_minus_direct_developed_pixels']
cout[base_c].sort_values('county_geoid').to_csv(cp,index=False,float_format='%.6f')
print('nodata sums valid coverage',int(tout.geometry_center_pixel_count.sum()),int(tout.raster_nodata_pixel_count.sum()),float(tout.raster_valid_coverage_pct.mean()),int(cout.direct_county_center_pixel_count.sum()),int(cout.direct_county_nodata_pixel_count.sum()),float(cout.direct_county_raster_pixel_count.sum()/cout.direct_county_center_pixel_count.sum()*100),int(cout.tract_nodata_pixel_count_sum.sum()),float(cout.tract_raster_pixel_count.sum()/cout.tract_center_pixel_count_sum.sum()*100))
