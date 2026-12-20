import geopandas as gpd, pandas as pd, numpy as np, os
from shapely.geometry import Point
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
# input load
tracts=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
acs=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str})
tracts['GEOID']=tracts.GEOID.astype(str)
ct=tracts[tracts.GEOID.str.startswith('42027')].copy()
ct=ct.merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
print('tract count popmissing invalid',len(ct),ct.total_population_est.isna().sum(),(~ct.geometry.is_valid).sum())
# county
counties=gpd.read_file(os.path.join(D,'counties.geojson'))
county=counties[counties.GEOID.astype(str)=='42027'].copy()
print('county',len(county),county[['GEOID','NAME','CENSUSAREA']].to_dict('records'))
# Hospital point locs
h=pd.read_csv(os.path.join(D,'hospitals.csv'))
h['latitude']=pd.to_numeric(h.latitude,errors='coerce');h['longitude']=pd.to_numeric(h.longitude,errors='coerce')
valid=h.status.eq('OPEN')&h.latitude.between(-90,90)&h.longitude.between(-180,180)&h.latitude.notna()&h.longitude.notna()
hosp=gpd.GeoDataFrame(h.loc[valid].copy(),geometry=gpd.points_from_xy(h.loc[valid].longitude,h.loc[valid].latitude),crs='EPSG:4326')
print('OPEN valid',len(hosp),'missing/invalid',int((h.status.eq('OPEN')&~valid).sum()))
crs_dist='EPSG:32618'; crs_area='EPSG:5070'
ctd=ct.to_crs(crs_dist); county_d=county.to_crs(crs_dist); hp=hosp.to_crs(crs_dist)
# Restrict facilities to within 10 km of county boundary (covers all contributing buffer areas)
county_geom=county_d.geometry.union_all() if hasattr(county_d.geometry,'union_all') else county_d.unary_union
hp['distance_to_county_m']=hp.geometry.distance(county_geom)
near=hp[hp.distance_to_county_m<=10000].copy()
print('facility within 10km of county geom',len(near),'counties',near.county.nunique(),'outside county',sum(near.county_fips.astype(str).str.zfill(5)!='42027'))
print(near[['hospital_id','name','county','state','type','status','distance_to_county_m']].sort_values('distance_to_county_m').head(12).to_string(index=False))
# Build buffer union in distance projection, then transform equal area
buffers=near.geometry.buffer(10000)
union_dist=unary_union(list(buffers))
union_area=gpd.GeoSeries([union_dist],crs=crs_dist).to_crs(crs_area).iloc[0]
ct_a=ct.to_crs(crs_area)
# clip analysis area to Centre county; county geometry
county_area=county.to_crs(crs_area).geometry.union_all()
union_county=union_area.intersection(county_area)
# calculate tract intersection/coverage area fraction, full cover status
ct_a['tract_area_m2']=ct_a.geometry.area
ct_a['covered_area_m2']=[g.intersection(union_county).area for g in ct_a.geometry]
ct_a['coverage_fraction']=(ct_a.covered_area_m2/ct_a.tract_area_m2).clip(0,1)
ct_a['population_est']=ct_a.total_population_est
# exact full-contained tolerance for numerical transforms (area outside tol)
ct_a['is_any_coverage']=ct_a.covered_area_m2>1.0
ct_a['is_fully_covered']=(ct_a.tract_area_m2-ct_a.covered_area_m2)<=max(1.0,ct_a.tract_area_m2.max()*1e-10)
ct_a['population_point_est']=ct_a.population_est*ct_a.coverage_fraction
ct_a['population_lower_bound']=np.where(ct_a.is_fully_covered,ct_a.population_est,0)
ct_a['population_upper_bound']=np.where(ct_a.is_any_coverage,ct_a.population_est,0)
print('sum',ct_a.population_est.sum(),'reach estimate lower upper',ct_a.population_point_est.sum(),ct_a.population_lower_bound.sum(),ct_a.population_upper_bound.sum())
print('tracts full/partial',ct_a.is_fully_covered.sum(),(ct_a.is_any_coverage & ~ct_a.is_fully_covered).sum(),'covered pct',ct_a.coverage_fraction.sum())
print(ct_a[['GEOID','population_est','coverage_fraction','population_point_est','is_fully_covered','is_any_coverage']].sort_values('coverage_fraction',ascending=False).to_string(index=False))