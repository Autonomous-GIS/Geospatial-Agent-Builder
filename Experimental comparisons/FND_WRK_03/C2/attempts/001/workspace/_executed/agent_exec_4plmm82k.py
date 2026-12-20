import os, json, time, warnings
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.mask import mask
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
tracts=gpd.read_file(D/'tracts_pa.gpkg'); counties=gpd.read_file(D/'counties.geojson')
acs=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
cp=pd.read_csv(D/'county_population.csv',dtype={'GEOID':'string','state_fips':'string','county_fips':'string'})
# normalize identifiers
tracts['GEOID']=tracts.GEOID.astype(str).str.zfill(11); acs['GEOID']=acs.GEOID.str.zfill(11)
counties['GEOID']=counties.GEOID.astype(str).str.zfill(5)
pa_counties=counties[counties.STATEFP.astype(str).str.zfill(2)=='42'].copy()
cp=cp[cp.state_name.eq('Pennsylvania')].copy(); cp['GEOID']=cp.GEOID.str.zfill(5)
# sanity keys
assert len(tracts)==3446 and tracts.GEOID.is_unique and acs.GEOID.is_unique
assert set(tracts.GEOID)==set(acs.GEOID)
assert len(pa_counties)==67 and pa_counties.GEOID.is_unique and set(pa_counties.GEOID)==set(cp.GEOID)
# tract population estimates
tract=tracts[['GEOID','STATEFP','COUNTYFP','TRACTCE','geometry']].merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
tract['total_population_est']=pd.to_numeric(tract.total_population_est,errors='coerce')
# project vectors to raster CRS
with rasterio.open(D/'landcover_pa.tif') as src:
    rcrs=src.crs
    tr=tract.to_crs(rcrs); co=pa_counties.to_crs(rcrs)
    devcodes={21,22,23,24}
    def count_dev(geom):
        # center-based pixel inclusion; mask crop does not include outside center cells
        arr, trans=mask(src,[geom],crop=True,all_touched=False,filled=False)
        a=arr[0]
        valid=~np.ma.getmaskarray(a)
        n=int(np.isin(a.data[valid],list(devcodes)).sum())
        total=int(valid.sum())
        return n,total
    t0=time.time(); tc=[]
    for geom in tr.geometry:
        tc.append(count_dev(geom))
    print('tract raster time',round(time.time()-t0,1))
    t0=time.time(); cc=[]
    for geom in co.geometry:
        cc.append(count_dev(geom))
    print('county raster time',round(time.time()-t0,1))
tr['developed_pixel_count']=np.array([x[0] for x in tc],dtype='int64'); tr['raster_pixel_count']=np.array([x[1] for x in tc],dtype='int64')
co['developed_pixel_count']=np.array([x[0] for x in cc],dtype='int64'); co['raster_pixel_count']=np.array([x[1] for x in cc],dtype='int64')
# establish county aggregation by tract ID first five FIPS digits
tract['county_geoid']=tract.GEOID.str[:5]
agg=tract.groupby('county_geoid',as_index=False).agg(tract_count=('GEOID','size'), tract_population_est=('total_population_est','sum'), tract_developed_pixels=('developed_pixel_count','sum'), tract_raster_pixels=('raster_pixel_count','sum'))
county=co[['GEOID','NAME','developed_pixel_count','raster_pixel_count']].merge(agg,left_on='GEOID',right_on='county_geoid',how='outer',validate='one_to_one').drop(columns='county_geoid').merge(cp[['GEOID','population_2024','county_name']],on='GEOID',how='outer',validate='one_to_one')
county['tract_minus_county_population']=county.tract_population_est-county.population_2024
county['population_difference_pct_of_county']=100*county.tract_minus_county_population/county.population_2024
county['tract_minus_direct_developed_pixels']=county.tract_developed_pixels-county.developed_pixel_count
county['developed_difference_pct_of_direct']=100*county.tract_minus_direct_developed_pixels/county.developed_pixel_count
# counts -> area in km2/acres (30x30m)
for df,cols in [(tract,['developed_pixel_count']), (county,['developed_pixel_count','tract_developed_pixels'])]:
    for c in cols:
        df[c.replace('pixel_count','area_km2')]=df[c]*900/1e6
        df[c.replace('pixel_count','area_acres')]=df[c]*900/4046.8564224
print('tract pop',tract.total_population_est.sum(),'county pop',cp.population_2024.sum(),'diff',tract.total_population_est.sum()-cp.population_2024.sum())
print('tract pix',tract.developed_pixel_count.sum(),'county pix direct',co.developed_pixel_count.sum(),'diff',tract.developed_pixel_count.sum()-co.developed_pixel_count.sum())
print('county geometry rows',len(county),'tract counts',agg.tract_count.min(),agg.tract_count.max(),'missing vals',county.isna().sum().to_dict())
print('top population diff abs\n',county.assign(absdiff=county.tract_minus_county_population.abs()).nlargest(8,'absdiff')[['GEOID','NAME','tract_count','tract_population_est','population_2024','tract_minus_county_population','population_difference_pct_of_county']].to_string(index=False))
print('top develop residual\n',county.assign(absdiff=county.tract_minus_direct_developed_pixels.abs()).nlargest(8,'absdiff')[['GEOID','NAME','tract_developed_pixels','developed_pixel_count','tract_minus_direct_developed_pixels','developed_difference_pct_of_direct']].to_string(index=False))
