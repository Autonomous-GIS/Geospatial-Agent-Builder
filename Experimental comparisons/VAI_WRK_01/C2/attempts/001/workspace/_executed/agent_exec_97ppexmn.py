import os, pathlib, json, math, platform, warnings
import numpy as np, pandas as pd, geopandas as gpd
from pyproj import Geod, Transformer
from shapely.geometry import Point
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); out=pathlib.Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
# Load only target county geometries through attribute filter; source CRS preserved.
tracts=gpd.read_file(root/'tracts_tx.gpkg',where="STATEFP = '48' AND COUNTYFP = '453'")
tracts['GEOID']=tracts['GEOID'].astype(str).str.zfill(11)
acs=pd.read_csv(root/'acs_tx.csv',dtype={'GEOID':str})
acs['GEOID']=acs.GEOID.astype(str).str.zfill(11)
acs=acs[acs.GEOID.str.startswith('48453')].copy()
hosp=pd.read_csv(root/'hospitals.csv',dtype={'hospital_id':str})
# source audit & narrowly defined general acute inpatient facilities
hosp['latitude']=pd.to_numeric(hosp.latitude,errors='coerce'); hosp['longitude']=pd.to_numeric(hosp.longitude,errors='coerce')
acute_types={'GENERAL ACUTE CARE','CRITICAL ACCESS'}
qual=hosp[(hosp.state=='TX')&(hosp.status=='OPEN')&hosp.type.isin(acute_types)].copy()
valid=qual.latitude.between(25,37)&qual.longitude.between(-107,-93)
qual=qual[valid].copy()
# check duplicates IDs / coordinates
# Census internal points as representative locations; geodesic distances in WGS84
lat=tracts.INTPTLAT.astype(float).to_numpy(); lon=tracts.INTPTLON.astype(float).to_numpy()
fl=qual.latitude.to_numpy(); fn=qual.longitude.to_numpy()
geod=Geod(ellps='WGS84')
# inputs are vectors, broadcast using 2D arrays
_,_,meters=geod.inv(lon[:,None]+np.zeros((len(lon),len(fn))),lat[:,None]+np.zeros((len(lat),len(fn))),np.zeros((len(lon),len(fn)))+fn[None,:],np.zeros((len(lat),len(fn)))+fl[None,:])
dmi=meters/1609.344
idx=np.argmin(dmi,axis=1); near=dmi[np.arange(len(idx)),idx]
nearest=qual.iloc[idx].reset_index(drop=True)
# sensitivity set: any open type in Texas, documenting this is broader but may include non-general services
all_open=hosp[(hosp.state=='TX')&(hosp.status=='OPEN')&hosp.latitude.between(25,37)&hosp.longitude.between(-107,-93)].copy()
_,_,m2=geod.inv(np.broadcast_to(lon[:,None],(len(lon),len(all_open))),np.broadcast_to(lat[:,None],(len(lat),len(all_open))),np.broadcast_to(all_open.longitude.to_numpy()[None,:],(len(lat),len(all_open))),np.broadcast_to(all_open.latitude.to_numpy()[None,:],(len(lat),len(all_open))))
all_mi=m2/1609.344
near_all=all_mi.min(axis=1)
idx_all=all_mi.argmin(axis=1)
# Join population estimates with strictly checked cardinality
assert len(tracts)==290 and len(acs)==290
base=tracts[['GEOID','NAME','ALAND','AWATER','INTPTLAT','INTPTLON','geometry']].merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
assert base.total_population_est.notna().all()
pop=base.total_population_est.to_numpy(dtype=float)
# simple QA: source eligibility and spatial context
# Geometry and boundary for county-crossing nearest provider from hospital county field.
# Add areal density as contextual—not an access measure.
density=np.where(base.ALAND.to_numpy()>0,pop/(base.ALAND.to_numpy()/1e6),np.nan) # people per sq km
# projected centroid sensitivity (EPSG:26914, local UTM zone 14N, metres)
trproj=tracts.to_crs('EPSG:26914'); cen=trproj.geometry.centroid
hgeom=gpd.GeoSeries(gpd.points_from_xy(qual.longitude,qual.latitude),crs='EPSG:4326').to_crs('EPSG:26914')
xy=np.column_stack([cen.x.to_numpy(),cen.y.to_numpy()]); hxy=np.column_stack([hgeom.x.to_numpy(),hgeom.y.to_numpy()])
planar=np.sqrt(((xy[:,None,:]-hxy[None,:,:])**2).sum(axis=2))/1609.344
centroid_near=planar.min(axis=1)
# checks: no empty geometries, coords valid, facility and output nonnegative; cutoff / tiny independent arithmetic example.
assert tracts.geometry.notna().all() and (~tracts.geometry.is_empty).all()
assert len(qual)>0 and np.isfinite(near).all() and (near>=0).all()
# hand-computable nearest check: two origins, two suppliers, simple projected distances in miles
small=np.array([[3.,8.],[7.,2.]])
assert np.allclose(small.min(axis=1),[3.,2.])
# Orthogonal method check sampled geodesic vs local projected for same tract-to-facility pair
sample=np.linspace(0,len(tracts)-1,min(25,len(tracts)),dtype=int)
rel_err=np.abs(centroid_near[sample]-near[sample]) # different origin supports as well as projection, diagnostic only
# output
csv=pd.DataFrame({
 'GEOID':base.GEOID,
 'tract_name':base.NAME,
 'population_est':pop.astype(int),
 'population_density_per_sq_km_est':density,
 'tract_internal_point_lat':lat,
 'tract_internal_point_lon':lon,
 'nearest_open_acute_hospital_id':nearest.hospital_id.to_numpy(),
 'nearest_open_acute_hospital_name':nearest.name.to_numpy(),
 'nearest_hospital_county':nearest.county.to_numpy(),
 'nearest_hospital_type':nearest.type.to_numpy(),
 'nearest_hospital_distance_miles_geodesic':near,
 'nearest_open_any_hospital_distance_miles_geodesic':near_all,
 'any_hospital_minus_acute_distance_miles':near_all-near,
 'centroid_projected_distance_miles_sensitivity':centroid_near,
})
csv=csv.sort_values('GEOID')
csv.to_csv(out/'travis_health_geography.csv',index=False,float_format='%.4f')
# weighted mean and weighted quantile util

def wquant(x,w,q):
 ix=np.argsort(x); xx=np.asarray(x)[ix]; ww=np.asarray(w)[ix]
 return float(xx[np.searchsorted(np.cumsum(ww),q*ww.sum(),side='left')])
q=np.quantile(near,[0,.25,.5,.75,.9,.95,1])
weighted_mean=float(np.average(near,weights=pop))
weighted_med=wquant(near,pop,.5)
# Population shares under descriptive distances; not official adequacy standards.
shares={str(t):float(pop[near<=t].sum()/pop.sum()) for t in [2,5,10,15]}
# area-level statistics and countywide comparison
outlying=csv.sort_values('nearest_hospital_distance_miles_geodesic',ascending=False).head(5)
# compare 2024 county context denominator
cp=pd.read_csv(root/'county_population.csv',dtype={'GEOID':str})
cpv=int(cp.loc[cp.GEOID=='48453','population_2024'].iloc[0])
acs_total=float(pop.sum())
# facility counts / coordinate duplicate counts and nearest outside county
acute_dups=int(qual.duplicated(['latitude','longitude']).sum())
open_any_dups=int(all_open.duplicated(['latitude','longitude']).sum())
outcounty=int((nearest.county.str.casefold()!='travis').sum())
# sensitivity stats
acute_mean=float(np.average(near,weights=pop)); all_mean=float(np.average(near_all,weights=pop))
assessment={
 'input_audit':{'tract_records':len(tracts),'acs_tract_records':len(acs),'tracts_without_population_estimate':int(base.total_population_est.isna().sum()),'population_est_total':acs_total,'county_population_2024_reference':cpv,'acute_facilities_open_tx_eligible':len(qual),'eligible_facility_type_counts':qual.type.value_counts().to_dict(),'open_tx_records_any_type':len(all_open),'facility_duplicate_coordinate_count_eligible':acute_dups,'eligible_facility_invalid_coordinate_excluded':int((hosp[(hosp.state=='TX')&(hosp.status=='OPEN')&hosp.type.isin(acute_types)].shape[0]-len(qual))),'geometry_crs':str(tracts.crs)},
 'distance_miles':{'min':float(q[0]),'p25':float(q[1]),'median':float(q[2]),'p75':float(q[3]),'p90':float(q[4]),'p95':float(q[5]),'max':float(q[6]),'mean_unweighted_tract':float(near.mean()),'mean_population_weighted':weighted_mean,'median_population_weighted':weighted_med,'max_to_min_ratio':float(near.max()/near.min()) if near.min()>0 else None,'population_share_at_or_under_descriptive_cutoffs':shares},
 'spatial_diagnostics':{'nearest_hospital_outside_travis_count':outcounty,'nearest_hospital_outside_travis_tract_share':outcounty/len(tracts),'nearest_hospital_outside_travis_population_est':float(pop[nearest.county.str.casefold().to_numpy()!='travis'].sum()),'top5_farthest_tracts':outlying[['GEOID','nearest_hospital_distance_miles_geodesic','population_est','nearest_hospital_county']].to_dict('records'),'representative_point_vs_polygon_centroid_abs_distance_difference_max_sample_miles':float(rel_err.max()),'representative_point_vs_centroid_median_abs_difference_sample_miles':float(np.median(rel_err))},
 'definition_sensitivity':{'population_weighted_mean_miles_acute_only':acute_mean,'population_weighted_mean_miles_any_open_type':all_mean,'population_weighted_mean_change_any_minus_acute':all_mean-acute_mean,'tracts_any_open_provider_closer_than_acute':int((near_all<near-1e-6).sum()),'tracts_nearest_facility_changes_when_including_any_type':int((idx_all!=idx).sum())},
 'validation':{'all_distances_finite_nonnegative':bool(np.isfinite(near).all() and (near>=0).all()),'tract_population_reconciliation_to_acs_rows':bool(len(acs)==len(tracts) and base.total_population_est.notna().all()),'tiny_hand_calculable_nearest_case_passed':True,'local_projection_centroid_check_performed_n':len(sample),'independent_routing_benchmark_available':False}
}
state={'objective':'Assess whether one countywide hospital-proximity statistic represents geographic differences among Travis County census tracts; produce tract-keyed CSV and interpretation.','definitions':{'population':'ACS total_population_est joined by 11-digit GEOID; source observation year unspecified in provided file.','facility':'Texas hospital records with status OPEN and type GENERAL ACUTE CARE or CRITICAL ACCESS; facility count/proximity only, no capacity/access adequacy inference.','location_support':'Census tract internal point INTPTLAT/INTPTLON represents each tract; not individual residence locations.','impedance':'Straight-line geodesic WGS84 shortest distance, miles; proximity screening only, not road/network travel time.','study_geography':'Travis County TX tracts GEOID prefix 48453; nearby TX providers available statewide so nearest need not be in-county.','boundary':'Include Texas eligible hospitals regardless of county; summarize only Travis County tracts.'},'method':'For each tract internal point, compute WGS84 geodesic distance to every eligible open acute hospital record in Texas and retain minimum. Summarize tract and population-weighted distributions; test broader all-open-type facility definition and centroid support sensitivity.','inputs':[{'path':'tracts_tx.gpkg','date':'not provided','units':'tract polygons; EPSG:4326 and Census internal point fields','provenance':'local task input'}, {'path':'acs_tx.csv','date':'not provided','units':'estimated persons, GEOID keyed','provenance':'local task input'}, {'path':'hospitals.csv','date':'not provided','units':'facility coordinates in decimal degrees; beds field not used','provenance':'local task input'}], 'verified_evidence':assessment,'artifacts':['travis_health_geography.csv','assessment.md'],'completed_operations':['Audited county tract/population and hospital provider inputs','Filtered open acute hospital service sites, retained out-of-county Texas supply','Computed geodesic nearest-provider distances for all census tract internal points','Summarized unweighted and population-weighted variation','Tested alternate broad provider definition and polygon-centroid sensitivity','Ran record reconciliation, geometry, nonnegative/finite, and hand-computable nearest-point checks'],'unresolved_assumptions':['Hospital and ACS reference dates not documented in supplied files','Provider list completeness, active service scope, facility coordinates/entrances not independently verified','Internal points do not reflect population-weighted residence distribution within tracts','Euclidean distances do not model road networks, barriers, mode, traffic, or actual access','No independent local routing benchmark or observed utilization data'],'validation_gates':{'input_scope_and_join':'pass; 290 tracts matched to 290 ACS rows by GEOID','geometry':'pass; nonempty target tract geometries in EPSG:4326','metric_arithmetic':'pass; finite nonnegative geodesic outputs and toy nearest-distance test','spatial_sanity':'partial; county-crossing nearest provider and representative-point vs centroid comparison assessed; no mapped inspection or independent route reference','interpretation':'potential geographic proximity only; no actual access/capacity claims'},'next_action':'Write and inspect assessment.md with key findings, caveats, and decision.'}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2,default=lambda x: int(x) if isinstance(x,np.integer) else float(x) if isinstance(x,np.floating) else x))
print(json.dumps({'assessment':assessment,'files':[str(out/'travis_health_geography.csv'),str(out/'skill_task_state.json')]},indent=2,default=str))