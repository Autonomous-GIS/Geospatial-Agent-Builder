import os, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.windows import from_bounds, Window
from rasterio.features import rasterize
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
tract=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
acs=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str})
county=gpd.read_file(os.path.join(D,'counties.geojson'))
county=county[county.STATEFP.astype(str).str.zfill(2)=='42'].copy()
pop=pd.read_csv(os.path.join(D,'county_population.csv'),dtype={'GEOID':str})
pop=pop[pop.state_fips.astype(str).str.zfill(2)=='42'].copy()
# stable IDs and attribution checks
tract.GEOID=tract.GEOID.astype(str).str.zfill(11); county.GEOID=county.GEOID.astype(str).str.zfill(5)
assert tract.GEOID.is_unique and county.GEOID.is_unique
assert set(tract.GEOID)==set(acs.GEOID)
assert set(county.GEOID)==set(pop.GEOID)
# independent zonal raster account by center-of-cell rasterization
analysis_crs='EPSG:5070'
tract=tract.to_crs(analysis_crs); county=county.to_crs(analysis_crs)
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as ds:
    assert ds.crs.to_string()==analysis_crs
    # common raster crop covering PA, padded by one cell
    minx,miny,maxx,maxy=county.total_bounds
    win=from_bounds(minx,miny,maxx,maxy,ds.transform).round_offsets().round_lengths()
    win=Window(max(0,int(win.col_off)-1),max(0,int(win.row_off)-1),0,0) if False else win
    c0=max(0,int(win.col_off)-1); r0=max(0,int(win.row_off)-1)
    c1=min(ds.width,int(win.col_off+win.width)+1); r1=min(ds.height,int(win.row_off+win.height)+1)
    win=Window(c0,r0,c1-c0,r1-r0); raster=ds.read(1,window=win); transform=ds.window_transform(win)
    print('crop',raster.shape,'raster vals',np.unique(raster))
    def cellcounts(gdf):
        shapes=[(geom, i) for i,geom in enumerate(gdf.geometry) if geom is not None and not geom.is_empty]
        ids=rasterize(shapes,out_shape=raster.shape,transform=transform,fill=-1,dtype='int32',all_touched=False)
        m=ids>=0
        # Develop class definitions from categorical land-cover codes 21-24
        developed=np.isin(raster,[21,22,23,24]) & m
        counts=np.bincount(ids[developed],minlength=len(gdf))
        # relevant counts of all mapped (nonzero) cells inside boundaries for coverage QA
        mapped=np.bincount(ids[m & (raster!=0)],minlength=len(gdf))
        area=np.bincount(ids[m],minlength=len(gdf))
        return counts,mapped,area
    tr_dev,tr_mapped,tr_all=cellcounts(tract)
    co_dev,co_mapped,co_all=cellcounts(county)
# assemble tract accounts
acs['GEOID']=acs.GEOID.astype(str).str.zfill(11)
tract['county_geoid']=tract.GEOID.str[:5]
tract_acct=tract[['GEOID','county_geoid','NAME','ALAND','AWATER']].merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
tract_acct['developed_pixels_30m']=tr_dev.astype('int64')
tract_acct['developed_land_km2']=tr_dev*900/1e6
tract_acct['developed_land_ha']=tr_dev*0.09
tract_acct=tract_acct.rename(columns={'NAME':'tract_name','ALAND':'census_land_area_m2','AWATER':'census_water_area_m2','total_population_est':'population_acs_est'})
tract_acct=tract_acct.sort_values('GEOID')
# group population, pixel based developed stats
agg=tract_acct.groupby('county_geoid',as_index=False).agg(tract_count=('GEOID','size'),tract_population=('population_acs_est','sum'),tract_developed_pixels=('developed_pixels_30m','sum'),tract_developed_land_km2=('developed_land_km2','sum'))
# independent county totals from separate county geography rasterization + county population input
county['county_geoid']=county.GEOID
county['county_name']=county.NAME
county['independent_developed_pixels']=co_dev.astype('int64')
county['independent_developed_land_km2']=co_dev*900/1e6
county['rasterized_all_cells']=co_all
ind=county[['county_geoid','county_name','independent_developed_pixels','independent_developed_land_km2','rasterized_all_cells']].merge(pop[['GEOID','population_2024']],left_on='county_geoid',right_on='GEOID',validate='one_to_one').drop(columns='GEOID')
rec=ind.merge(agg,on='county_geoid',how='outer',validate='one_to_one')
rec['population_difference_tract_minus_county']=rec.tract_population-rec.population_2024
rec['population_difference_pct_of_county']=100*rec.population_difference_tract_minus_county/rec.population_2024
rec['developed_land_difference_km2_tract_minus_county']=rec.tract_developed_land_km2-rec.independent_developed_land_km2
rec['developed_land_difference_pct_of_county']=100*rec.developed_land_difference_km2_tract_minus_county/rec.independent_developed_land_km2.replace(0,np.nan)
# county raster independent vs tract total pixel counts; direct audit of boundary rasterization
rec['developed_pixel_difference_tract_minus_county']=rec.tract_developed_pixels-rec.independent_developed_pixels
# write outputs
os.makedirs(W,exist_ok=True)
tract_acct.to_csv(os.path.join(W,'tract_accounts.csv'),index=False)
rec.to_csv(os.path.join(W,'county_reconciliation.csv'),index=False)
print('tract rows',len(tract_acct),'county rows',len(rec))
print('pop totals tract/county',rec.tract_population.sum(),rec.population_2024.sum(),'delta',rec.population_difference_tract_minus_county.sum())
print('developed totals tracts/counties km2',rec.tract_developed_land_km2.sum(),rec.independent_developed_land_km2.sum(),'delta',rec.developed_land_difference_km2_tract_minus_county.sum())
print('diffs absolute top county pop',rec.assign(absdiff=rec.population_difference_tract_minus_county.abs()).nlargest(5,'absdiff')[['county_name','tract_population','population_2024','population_difference_tract_minus_county','population_difference_pct_of_county']].to_string(index=False))
print('land pixel diff nonzero',int((rec.developed_pixel_difference_tract_minus_county!=0).sum()),'max abs',rec.developed_pixel_difference_tract_minus_county.abs().max())
print('tract totals pop',tract_acct.population_acs_est.sum(),'land',tract_acct.developed_land_km2.sum(),'tract no cells',sum(tr_dev==0),'county cells',co_dev.sum())