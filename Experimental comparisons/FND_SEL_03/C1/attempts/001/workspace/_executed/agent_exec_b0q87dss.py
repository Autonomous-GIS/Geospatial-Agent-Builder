import os, json, pandas as pd, geopandas as gpd, numpy as np
from shapely.geometry import mapping
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
os.makedirs(W,exist_ok=True)
# Rebuild analysis deterministically
tracts=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); tracts['GEOID']=tracts.GEOID.astype(str)
acs=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str})
ct=tracts[tracts.GEOID.str.startswith('42027')].copy().merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
counties=gpd.read_file(os.path.join(D,'counties.geojson')); county=counties[counties.GEOID.astype(str)=='42027'].copy()
h=pd.read_csv(os.path.join(D,'hospitals.csv'))
h['latitude']=pd.to_numeric(h.latitude,errors='coerce'); h['longitude']=pd.to_numeric(h.longitude,errors='coerce')
valid=h.status.eq('OPEN') & h.latitude.between(-90,90) & h.longitude.between(-180,180) & h.latitude.notna() & h.longitude.notna()
hosp=gpd.GeoDataFrame(h.loc[valid].copy(),geometry=gpd.points_from_xy(h.loc[valid].longitude,h.loc[valid].latitude),crs='EPSG:4326')
crs_d='EPSG:32618'; crs_a='EPSG:5070'
ctd=ct.to_crs(crs_d); county_d=county.to_crs(crs_d); hp=hosp.to_crs(crs_d)
cgeom=county_d.geometry.unary_union
hp['distance_to_county_m']=hp.geometry.distance(cgeom)
near=hp[hp.distance_to_county_m<=10000].copy().reset_index(drop=True)
near['outside_centre_county']=near.county_fips.astype(str).str.zfill(5)!='42027'
near['buffer_radius_m']=10000
buffers=gpd.GeoDataFrame(near[['hospital_id','name','state','county','type','status','outside_centre_county','buffer_radius_m']].copy(),geometry=near.geometry.buffer(10000),crs=crs_d)
union_d=unary_union(list(buffers.geometry))
union_a=gpd.GeoSeries([union_d],crs=crs_d).to_crs(crs_a).iloc[0]
county_a=county.to_crs(crs_a).geometry.unary_union
union_in_county=union_a.intersection(county_a)
cta=ct.to_crs(crs_a).copy(); cta['tract_area_m2']=cta.geometry.area
cta['covered_area_m2']=[g.intersection(union_in_county).area for g in cta.geometry]
cta['coverage_fraction']=(cta.covered_area_m2/cta.tract_area_m2).clip(0,1)
cta['is_any_coverage']=cta.covered_area_m2>1.0
cta['is_fully_covered']=(cta.tract_area_m2-cta.covered_area_m2)<=1.0
cta['population_est']=cta.total_population_est.astype(float)
cta['pop_point_est']=cta.population_est*cta.coverage_fraction
cta['pop_lower_bound']=np.where(cta.is_fully_covered,cta.population_est,0.0)
cta['pop_upper_bound']=np.where(cta.is_any_coverage,cta.population_est,0.0)
# Ensure no missing population and expected geography
assert len(cta)==41 and cta.population_est.notna().all() and cta.geometry.is_valid.all()
point=float(cta.pop_point_est.sum()); lower=float(cta.pop_lower_bound.sum()); upper=float(cta.pop_upper_bound.sum()); county_pop=float(cta.population_est.sum())
assert lower<=point<=upper<=county_pop
# CSV: headline summary, retaining fractional calculation precision
summary=pd.DataFrame([{
 'geography':'Centre County, Pennsylvania residents',
 'distance_threshold_km':10,
 'distance_measure':'straight-line Euclidean from recorded facility point',
 'population_point_estimate':point,
 'population_lower_bound':lower,
 'population_upper_bound':upper,
 'county_population_estimate':county_pop,
 'point_estimate_pct_county_population':100*point/county_pop,
 'lower_bound_pct_county_population':100*lower/county_pop,
 'upper_bound_pct_county_population':100*upper/county_pop,
 'open_facilities_within_10km_of_county_boundary':len(near),
 'such_facilities_outside_centre_county':int(near.outside_centre_county.sum()),
 'tracts_fully_covered':int(cta.is_fully_covered.sum()),
 'tracts_partly_covered':int((cta.is_any_coverage & ~cta.is_fully_covered).sum()),
 'tracts_uncovered':int((~cta.is_any_coverage).sum()),
 'area_allocation':'uniform within tract polygon area; unique union of facility buffers',
 'bounds_definition':'all residents in fully covered tracts (lower); all residents in any-intersected tracts (upper)',
 'facility_rule':'all records with status OPEN and valid coordinates; no facility-type exclusion',
 'analysis_crs':'EPSG:32618 for 10 km buffers; EPSG:5070 for area allocation',
 'population_vintage':'not stated in provided ACS CSV'
}])
summary.to_csv(os.path.join(W,'population_reach.csv'),index=False,float_format='%.6f')
# Build geopackage layers in EPSG:5070, with field names compatible with GPKG
tract_layer=cta[['GEOID','NAME','total_population_est','coverage_fraction','covered_area_m2','tract_area_m2','pop_point_est','pop_lower_bound','pop_upper_bound','is_any_coverage','is_fully_covered','geometry']].copy()
tract_layer=tract_layer.rename(columns={'total_population_est':'pop_est'})
tract_layer.to_file(os.path.join(W,'coverage.gpkg'),layer='centre_tracts',driver='GPKG')
# facility points (include identity, distance to county and outside indicator)
near_pts=near.to_crs(crs_a)
keep=['hospital_id','name','state','county','type','status','distance_to_county_m','outside_centre_county','geometry']
near_pts[keep].to_file(os.path.join(W,'coverage.gpkg'),layer='nearby_open_hospitals',driver='GPKG',mode='a')
# facility buffer polygons
buffers.to_crs(crs_a).to_file(os.path.join(W,'coverage.gpkg'),layer='facility_buffers_10km',driver='GPKG',mode='a')
gpd.GeoDataFrame({'name':['Centre County'],'GEOID':['42027']},geometry=county_a and [county_a],crs=crs_a).to_file(os.path.join(W,'coverage.gpkg'),layer='county_boundary',driver='GPKG',mode='a')
gpd.GeoDataFrame({'threshold_km':[10.0],'method':['union of open-facility Euclidean buffers, clipped to Centre County']},geometry=[union_in_county],crs=crs_a).to_file(os.path.join(W,'coverage.gpkg'),layer='coverage_union',driver='GPKG',mode='a')
print('summary',summary.to_dict('records')[0]); print('gpkg layers',gpd.list_layers(os.path.join(W,'coverage.gpkg')))
print('files',[(f,os.path.getsize(os.path.join(W,f))) for f in ['population_reach.csv','coverage.gpkg']])