import os, time, json
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd,rasterio
from rasterio.mask import mask
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
tracts=gpd.read_file(D/'tracts_pa.gpkg'); counties=gpd.read_file(D/'counties.geojson')
acs=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':'string'}); cp=pd.read_csv(D/'county_population.csv',dtype={'GEOID':'string','state_fips':'string','county_fips':'string'})
tracts['GEOID']=tracts.GEOID.astype(str).str.zfill(11); acs['GEOID']=acs.GEOID.str.zfill(11); counties['GEOID']=counties.GEOID.astype(str).str.zfill(5)
pa_counties=counties[counties.STATEFP.astype(str).str.zfill(2)=='42'].copy(); cp=cp[cp.state_name.eq('Pennsylvania')].copy(); cp['GEOID']=cp.GEOID.str.zfill(5)
assert len(tracts)==3446 and tracts.GEOID.is_unique and acs.GEOID.is_unique and set(tracts.GEOID)==set(acs.GEOID)
assert len(pa_counties)==67 and pa_counties.GEOID.is_unique and set(pa_counties.GEOID)==set(cp.GEOID)
tract=tracts[['GEOID','STATEFP','COUNTYFP','TRACTCE','NAME','ALAND','AWATER','geometry']].merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
tract['total_population_est']=pd.to_numeric(tract.total_population_est,errors='coerce'); tract['county_geoid']=tract.GEOID.str[:5]
with rasterio.open(D/'landcover_pa.tif') as src:
 rcrs=src.crs; tr=tract.to_crs(rcrs); co=pa_counties.to_crs(rcrs); codes={21,22,23,24}
 def cnt(geom):
  a=mask(src,[geom],crop=True,all_touched=False,filled=False)[0][0]; v=~np.ma.getmaskarray(a)
  return int(np.isin(a.data[v],list(codes)).sum()),int(v.sum())
 tc=[cnt(g) for g in tr.geometry]; cc=[cnt(g) for g in co.geometry]
tract['developed_pixel_count']=np.array([x[0] for x in tc],dtype='int64'); tract['raster_pixel_count']=np.array([x[1] for x in tc],dtype='int64')
co['developed_pixel_count']=np.array([x[0] for x in cc],dtype='int64'); co['raster_pixel_count']=np.array([x[1] for x in cc],dtype='int64')
agg=tract.groupby('county_geoid',as_index=False).agg(tract_count=('GEOID','size'),tract_population_est=('total_population_est','sum'),tract_developed_pixels=('developed_pixel_count','sum'),tract_raster_pixels=('raster_pixel_count','sum'))
county=co[['GEOID','NAME','developed_pixel_count','raster_pixel_count']].merge(agg,left_on='GEOID',right_on='county_geoid',how='outer',validate='one_to_one').drop(columns='county_geoid').merge(cp[['GEOID','population_2024','county_name']],on='GEOID',how='outer',validate='one_to_one')
county['tract_minus_county_population']=county.tract_population_est-county.population_2024
county['population_difference_pct_of_county']=100*county.tract_minus_county_population/county.population_2024
county['tract_minus_direct_developed_pixels']=county.tract_developed_pixels-county.developed_pixel_count
county['developed_difference_pct_of_direct']=100*county.tract_minus_direct_developed_pixels/county.developed_pixel_count
for c in ['developed_pixel_count','tract_developed_pixels']:
 county[c.replace('pixel_count','area_km2')]=county[c]*900/1e6; county[c.replace('pixel_count','area_acres')]=county[c]*900/4046.8564224
tract['developed_area_km2']=tract.developed_pixel_count*900/1e6; tract['developed_area_acres']=tract.developed_pixel_count*900/4046.8564224
print('totals pop tract / county',tract.total_population_est.sum(),cp.population_2024.sum(),tract.total_population_est.sum()-cp.population_2024.sum())
print('land pixels tract / county',tract.developed_pixel_count.sum(),co.developed_pixel_count.sum(),tract.developed_pixel_count.sum()-co.developed_pixel_count.sum())
print('county rows',len(county),'tracts county min/max',agg.tract_count.min(),agg.tract_count.max(),'missing',county.isna().sum().to_dict())
print('top pop diff'); print(county.assign(a=county.tract_minus_county_population.abs()).nlargest(8,'a')[['GEOID','NAME','tract_count','tract_population_est','population_2024','tract_minus_county_population','population_difference_pct_of_county']].to_string(index=False))
print('top land diff'); print(county.assign(a=county.tract_minus_direct_developed_pixels.abs()).nlargest(8,'a')[['GEOID','NAME','tract_developed_pixels','developed_pixel_count','tract_minus_direct_developed_pixels','developed_difference_pct_of_direct']].to_string(index=False))
