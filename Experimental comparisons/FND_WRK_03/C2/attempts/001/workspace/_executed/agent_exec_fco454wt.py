import os, json, time
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd,rasterio
from rasterio.mask import mask
from shapely.ops import unary_union
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
tracts=gpd.read_file(D/'tracts_pa.gpkg'); counties=gpd.read_file(D/'counties.geojson')
acs=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':'string'}); cp=pd.read_csv(D/'county_population.csv',dtype={'GEOID':'string','state_fips':'string','county_fips':'string'})
tracts['GEOID']=tracts.GEOID.astype(str).str.zfill(11); acs['GEOID']=acs.GEOID.str.zfill(11); counties['GEOID']=counties.GEOID.astype(str).str.zfill(5)
pa_counties=counties[counties.STATEFP.astype(str).str.zfill(2)=='42'].copy(); cp=cp[cp.state_name.eq('Pennsylvania')].copy(); cp['GEOID']=cp.GEOID.str.zfill(5)
assert len(tracts)==3446 and tracts.GEOID.is_unique and acs.GEOID.is_unique and set(tracts.GEOID)==set(acs.GEOID)
assert len(pa_counties)==67 and pa_counties.GEOID.is_unique and set(pa_counties.GEOID)==set(cp.GEOID)
tract=tracts[['GEOID','STATEFP','COUNTYFP','TRACTCE','NAME','ALAND','AWATER','geometry']].merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
tract['county_geoid']=tract.GEOID.str[:5]; tract['total_population_est']=pd.to_numeric(tract.total_population_est,errors='coerce')
with rasterio.open(D/'landcover_pa.tif') as src:
 tr=tract.to_crs(src.crs); co=pa_counties.to_crs(src.crs); devcodes=[21,22,23,24]
 def cnt(geom):
  a=mask(src,[geom],crop=True,all_touched=False,filled=False)[0][0]; v=~np.ma.getmaskarray(a)
  return int(np.isin(a.data[v],devcodes).sum()),int(v.sum())
 tc=[cnt(g) for g in tr.geometry]; cc=[cnt(g) for g in co.geometry]
 pixel_area=abs(src.transform.a*src.transform.e)
assert pixel_area==900
tract['developed_pixel_count']=np.array([x[0] for x in tc],dtype='int64'); tract['raster_pixel_count']=np.array([x[1] for x in tc],dtype='int64')
co['developed_pixel_count']=np.array([x[0] for x in cc],dtype='int64'); co['raster_pixel_count']=np.array([x[1] for x in cc],dtype='int64')
tract['developed_area_km2']=tract.developed_pixel_count*pixel_area/1e6
tract['developed_area_acres']=tract.developed_pixel_count*pixel_area/4046.8564224
agg=tract.groupby('county_geoid',as_index=False).agg(tract_count=('GEOID','size'),tract_population_sum=('total_population_est','sum'),tract_developed_pixel_count=('developed_pixel_count','sum'),tract_raster_pixel_count=('raster_pixel_count','sum'))
county=co[['GEOID','NAME','developed_pixel_count','raster_pixel_count','geometry']].merge(agg,left_on='GEOID',right_on='county_geoid',how='outer',validate='one_to_one').drop(columns='county_geoid').merge(cp[['GEOID','population_2024','county_name']],on='GEOID',how='outer',validate='one_to_one')
county['tract_minus_county_population']=county.tract_population_sum-county.population_2024
county['population_difference_pct_of_county']=100*county.tract_minus_county_population/county.population_2024
county['tract_minus_direct_developed_pixels']=county.tract_developed_pixel_count-county.developed_pixel_count
county['developed_difference_pct_of_direct']=100*county.tract_minus_direct_developed_pixels/county.developed_pixel_count
county['direct_developed_area_km2']=county.developed_pixel_count*pixel_area/1e6
county['tract_developed_area_km2']=county.tract_developed_pixel_count*pixel_area/1e6
county['developed_difference_km2']=county.tract_minus_direct_developed_pixels*pixel_area/1e6
county['direct_developed_area_acres']=county.developed_pixel_count*pixel_area/4046.8564224
county['tract_developed_area_acres']=county.tract_developed_pixel_count*pixel_area/4046.8564224
# Geometry coverage / symmetric difference, tract union by county vs county boundary, EPSG:5070
trgeom=tract.assign(geometry=tr.to_crs(5070).geometry) if False else tract.to_crs(5070)
cogeom=co.to_crs(5070)
geomstats=[]
for _, crow in cogeom.iterrows():
 tgeoms=trgeom.loc[trgeom.county_geoid.eq(crow.GEOID),'geometry'].tolist()
 union=unary_union(tgeoms)
 inter=union.intersection(crow.geometry).area
 geomstats.append((crow.GEOID, union.area/1e6, crow.geometry.area/1e6, (union.difference(crow.geometry).area)/1e6, (crow.geometry.difference(union).area)/1e6, union.symmetric_difference(crow.geometry).area/1e6))
gs=pd.DataFrame(geomstats,columns=['GEOID','tract_union_area_km2','county_geometry_area_km2','tract_outside_county_km2','county_uncovered_by_tracts_km2','symmetric_difference_km2'])
county=county.merge(gs,on='GEOID',how='left',validate='one_to_one')
# final fields
tract_out=tract.drop(columns='geometry').copy()
tract_out['county_fips']=tract_out.GEOID.str[:5]
tract_out=tract_out.rename(columns={'GEOID':'tract_geoid','NAME':'tract_name','total_population_est':'tract_population_est'})
tract_cols=['tract_geoid','county_fips','STATEFP','COUNTYFP','TRACTCE','tract_name','tract_population_est','developed_pixel_count','developed_area_km2','developed_area_acres','raster_pixel_count','ALAND','AWATER']
tract_out=tract_out[tract_cols]
county_out=county.drop(columns='geometry').rename(columns={'GEOID':'county_geoid','NAME':'county_name_geometry','population_2024':'independent_county_population_2024','developed_pixel_count':'direct_county_developed_pixel_count','raster_pixel_count':'direct_county_raster_pixel_count'})
county_cols=['county_geoid','county_name','county_name_geometry','tract_count','tract_population_sum','independent_county_population_2024','tract_minus_county_population','population_difference_pct_of_county','direct_county_developed_pixel_count','direct_developed_area_km2','direct_developed_area_acres','tract_developed_pixel_count','tract_developed_area_km2','tract_developed_area_acres','tract_minus_direct_developed_pixels','developed_difference_km2','developed_difference_pct_of_direct','direct_county_raster_pixel_count','tract_raster_pixel_count','tract_union_area_km2','county_geometry_area_km2','tract_outside_county_km2','county_uncovered_by_tracts_km2','symmetric_difference_km2']
county_out=county_out[county_cols].sort_values('county_geoid')
tract_out=tract_out.sort_values('tract_geoid')
tract_out.to_csv(W/'tract_accounts.csv',index=False,float_format='%.6f')
county_out.to_csv(W/'county_reconciliation.csv',index=False,float_format='%.6f')
# checks summaries
print('population',tract_out.tract_population_est.sum(),county_out.independent_county_population_2024.sum(),tract_out.tract_population_est.sum()-county_out.independent_county_population_2024.sum(),(tract_out.tract_population_est.sum()/county_out.independent_county_population_2024.sum()-1)*100)
print('developed pixel totals',tract_out.developed_pixel_count.sum(),county_out.direct_county_developed_pixel_count.sum(),tract_out.developed_pixel_count.sum()-county_out.direct_county_developed_pixel_count.sum(), 'km2 diff', (tract_out.developed_pixel_count.sum()-county_out.direct_county_developed_pixel_count.sum())*.0009)
print('geometry total symmetric diff km2',gs.symmetric_difference_km2.sum(),'outside',gs.tract_outside_county_km2.sum(),'uncovered',gs.county_uncovered_by_tracts_km2.sum())
print('largest area percentage diff'); print(county_out.assign(abs_pct=county_out.developed_difference_pct_of_direct.abs()).nlargest(8,'abs_pct')[['county_geoid','county_name','direct_developed_area_km2','tract_developed_area_km2','developed_difference_km2','developed_difference_pct_of_direct','symmetric_difference_km2']].to_string(index=False))
print('largest pop percentage diff'); print(county_out.assign(abs_pct=county_out.population_difference_pct_of_county.abs()).nlargest(8,'abs_pct')[['county_geoid','county_name','tract_population_sum','independent_county_population_2024','tract_minus_county_population','population_difference_pct_of_county']].to_string(index=False))
print('area totals tract and direct km2',tract_out.developed_area_km2.sum(),county_out.direct_developed_area_km2.sum())
print('output shapes',tract_out.shape,county_out.shape)
