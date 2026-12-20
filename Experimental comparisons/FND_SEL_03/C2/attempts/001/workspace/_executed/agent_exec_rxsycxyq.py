import os, pathlib, json, math
import pandas as pd, geopandas as gpd
from shapely.ops import unary_union
from pyproj import Geod
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
CRS='EPSG:32618'; R=10000.0; QS=64
# Load source data and join tract totals one-to-one
tr=gpd.read_file(b/'tracts_pa.gpkg'); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11)
acs=pd.read_csv(b/'acs_pa.csv',dtype={'GEOID':'string'}); acs['GEOID']=acs.GEOID.str.zfill(11)
assert tr.GEOID.is_unique and acs.GEOID.is_unique and set(tr.GEOID)==set(acs.GEOID)
tr=tr.merge(acs[['GEOID','total_population_est']],on='GEOID',validate='one_to_one')
tr['total_population_est']=pd.to_numeric(tr.total_population_est,errors='raise')
ctr=tr[tr.GEOID.str.startswith('42027')].copy().to_crs(CRS)
assert len(ctr)==41 and ctr.geometry.is_valid.all() and ctr.total_population_est.notna().all()
tract_union=unary_union(list(ctr.geometry))
# All recorded OPEN hospitals, locations screened against target tract geography (not county name alone).
h=pd.read_csv(b/'hospitals.csv',dtype={'hospital_id':'string','county_fips':'string'})
h['hospital_id']=h.hospital_id.astype(str)
h=h[h.status.eq('OPEN') & h.latitude.notna() & h.longitude.notna()].copy()
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(CRS)
hg['distance_to_centre_tracts_km']=hg.geometry.distance(tract_union)/1000
sites=hg[hg.distance_to_centre_tracts_km <= 10].copy()
assert len(sites)==4 and sites.hospital_id.nunique()==4
# Distance catchments, dissolve to unique covered resident population.
site_buffers=[geom.buffer(R,quad_segs=QS) for geom in sites.geometry]
catchment=unary_union(site_buffers)
covered=catchment.intersection(tract_union)
# Area-weighted tract counts and identification bounds from tract totals.
records=[]
for row in ctr.itertuples():
    inter=row.geometry.intersection(catchment)
    ia=0.0 if inter.is_empty else inter.area
    sa=row.geometry.area
    frac=max(0.0,min(1.0,ia/sa))
    pop=float(row.total_population_est)
    wholly_covered=row.geometry.difference(catchment).area <= 1.0 # <=1 m2 numerical tolerance
    touched=ia > 1.0
    records.append({'GEOID':row.GEOID,'population_est':pop,'tract_area_km2':sa/1e6,
        'covered_area_km2':ia/1e6,'covered_area_fraction':frac,
        'area_weighted_population':pop*frac,
        'lower_bound_population':pop if wholly_covered else 0.0,
        'upper_bound_population':pop if touched else 0.0,
        'coverage_class':'fully_covered' if wholly_covered else ('partly_covered' if touched else 'not_covered'),
        'geometry':row.geometry})
tract_cov=gpd.GeoDataFrame(records,geometry='geometry',crs=CRS)
pop_total=float(tract_cov.population_est.sum())
lo=float(tract_cov.lower_bound_population.sum()); est=float(tract_cov.area_weighted_population.sum()); hi=float(tract_cov.upper_bound_population.sum())
assert 0<=lo<=est<=hi<=pop_total
assert (tract_cov.covered_area_fraction.between(0,1)).all()
assert abs(pop_total-158576.0)<1e-6
# Count the estimate for unique covered population: union, not sum of site-specific allocations.
# Sensitivity check with same method and population universe at 5/10/15 km.
sensitivity=[]
for radius in (5000,10000,15000):
    u=unary_union([geom.buffer(radius,quad_segs=QS) for geom in sites.geometry])
    v=[]
    for row in ctr.itertuples():
        intr=row.geometry.intersection(u); area=0 if intr.is_empty else intr.area; pop=float(row.total_population_est)
        v.append((pop*area/row.geometry.area,pop if row.geometry.difference(u).area<=1 else 0,pop if area>1 else 0))
    sensitivity.append({'radius_km':radius/1000,'lower':sum(x[1] for x in v),'point':sum(x[0] for x in v),'upper':sum(x[2] for x in v)})
assert all(sensitivity[i]['point']<=sensitivity[i+1]['point']+1e-6 for i in range(2))
# Area partition and independent geometry checks
area_gap_km2=abs(sum(ctr.geometry.area)-tract_union.area)/1e6
# separate source county geometry used only for QA; do not use for population clipping due observed mismatch
co=gpd.read_file(b/'counties.geojson'); co['GEOID']=co.GEOID.astype(str).str.zfill(5)
county=co[co.GEOID.eq('42027')]
assert len(county)==1
county_projected=county.to_crs(CRS).geometry.iloc[0]
symdiff_km2=tract_union.symmetric_difference(county_projected).area/1e6
county_outside_tracts_km2=county_projected.difference(tract_union).area/1e6
tracts_outside_county_km2=tract_union.difference(county_projected).area/1e6
# local projection spot check: UTM vs geodesic for county centroid to one site
center=tract_union.centroid
site0=sites.geometry.iloc[0]
ll=gpd.GeoSeries([center,site0],crs=CRS).to_crs('EPSG:4326')
_,_,geod_dist=Geod(ellps='WGS84').inv(ll.iloc[0].x,ll.iloc[0].y,ll.iloc[1].x,ll.iloc[1].y)
proj_dist=center.distance(site0); dist_rel_abs=abs(proj_dist-geod_dist)/geod_dist
# Save summary CSV, numeric unrounded; each row an interpretation, not a CI.
metadata={'geography':'Centre County, Pennsylvania (41 county-coded census tracts; GEOID prefix 42027)',
 'population_universe_est':pop_total,'population_measure':'residents (tract total_population_est)',
 'population_source':'acs_pa.csv; source file provides no survey/reference year or margin of error',
 'facility_rule':'all hospital records with status exactly OPEN; any state; point location within 10 km of Centre tract geography',
 'distance':'straight-line Euclidean, 10,000 m, EPSG:32618 (WGS 84 / UTM zone 18N); inclusive threshold represented by 64-segment buffers',
 'aggregation':'unique resident coverage; dissolved union of all facility buffers; overlap counted once',
 'allocation':'area-weighted tract counts for point estimate; uniform population within each tract',
 'bounds_definition':'lower=sum populations of fully covered tracts; upper=sum populations of any intersected tracts; identification bounds, not confidence interval'}
rows=[]
for typ,val,interpretation in [('lower_bound',lo,'All residents in fully covered tracts; zero assigned in partially touched tracts.'),('area_weighted_point_estimate',est,'Tract population multiplied by fraction of tract area in the dissolved 10 km coverage.'),('upper_bound',hi,'All residents in any tract intersecting the dissolved 10 km coverage.')]:
    rows.append({'estimate_type':typ,'population_estimate':val,'share_of_centre_population':val/pop_total,'population_universe_est':pop_total,'units':'people (modeled/tract-based)',**metadata,'interpretation':interpretation})
pd.DataFrame(rows).to_csv(w/'population_reach.csv',index=False)
# Write useful, inspectable spatial layers to a single GPKG
out=w/'coverage.gpkg'
if out.exists(): out.unlink()
site_cols=['hospital_id','name','state','county','county_fips','type','status','beds','source','distance_to_centre_tracts_km','geometry']
sites[site_cols].to_file(out,layer='open_hospitals_10km',driver='GPKG',index=False)
gpd.GeoDataFrame([{'radius_m':R,'buffer_quad_segs':QS,'feature_count':len(sites),'geometry':catchment}],crs=CRS).to_file(out,layer='catchment_union_10km',driver='GPKG',index=False)
gpd.GeoDataFrame([{'covered_area_km2':covered.area/1e6,'definition':'union of 10 km hospital buffers intersected with Centre County-coded tract union','geometry':covered}],crs=CRS).to_file(out,layer='centre_covered_area',driver='GPKG',index=False)
tract_cov.to_file(out,layer='tract_coverage_estimates',driver='GPKG',index=False)
# Task state record
state={'objective':'Estimate unique Centre County resident population within 10 km of any recorded OPEN hospital, including out-of-county facilities; provide defensible tract-support bounds, area-weighted point estimate, artifacts, and reliability assessment.',
'definitions':{'resident_geography':'41 Pennsylvania census tracts whose GEOID starts 42027; population universe 158,576','distance':'planar Euclidean distance in EPSG:32618, 10,000 m','facility':'hospital rows status exactly OPEN, irrespective of facility subtype or county; site catchment if its 10 km buffer intersects target tract union','aggregation':'union/dissolve catchments, unique population counted once','bounds':'fully covered tract totals as lower; any touched tract totals as upper','point':'area-weighted tract population assuming uniform density within each tract'},
'method':'Reproject tract geometries and OPEN hospital points to WGS 84 / UTM zone 18N; choose all OPEN points <=10 km from union of target tract polygons; create 10 km buffers at quad_segs=64; dissolve; compute intersections with each target tract; area allocate counts; aggregate unique coverage.',
'inputs':[{'path':'tracts_pa.gpkg','fields':['GEOID','geometry'],'crs':'EPSG:4326','vintage':'not given in input metadata'}, {'path':'acs_pa.csv','fields':['GEOID','total_population_est'],'population_date':'not given','units':'people, inferred from field label'}, {'path':'hospitals.csv','fields':['hospital_id','latitude','longitude','status','type','county_fips','source'],'record_date':'not given'}, {'path':'counties.geojson','role':'QA only; not used to clip population geography','crs':'EPSG:4326'}],
'evidence_and_artifacts':{'input_audits':'41 Centre tract records and exact one-to-one match to ACS rows; 3446 unique tract keys matched statewide; 4 OPEN hospital sites selected: 3 Centre + 1 Blair County, PA','outputs':['population_reach.csv','coverage.gpkg','decision_note.md'],'primary_estimates_people':{'lower':lo,'area_weighted_point':est,'upper':hi},'sensitivity_5_10_15km':sensitivity,'county_tract_geometry_symmetric_difference_km2':symdiff_km2,'county_geometry_not_used_for_denominator':True,'projection_spot_check_relative_difference':dist_rel_abs},
'completed_operations':['Audited CRS, geometry validity, ID uniqueness, missing/negative population and hospital coordinates/status','Matched source tracts and ACS population one-to-one','Selected OPEN hospitals by point-to-target-tract distance, including Blair County hospital','Dissolved overlapping buffers and computed unique-coverage area intersections','Calculated bounds and area-weighted estimate','Checked estimate within bounds and share within source population total','Checked nested 5/10/15 km estimates monotonic','Created CSV, GeoPackage, and decision note'],
'assumptions_unresolved':['Population year, ACS survey period, margin of error, and source processing are not supplied','Hospital status/coordinates are as-recorded with no record date or current-operational validation','Uniform population within tract for point estimate','Euclidean proximity is not travel accessibility; all OPEN types included','County polygon and target tract geometry disagree substantially; tract GEOIDs/tract polygons define residency support'],
'validation':{'input_geometry_valid':True,'tract_population_join_one_to_one':True,'output_bounds_ordered':True,'area_weighted_shares_within_0_1':True,'nested_radius_monotonicity':True,'circle_polygon_area_relative_shortfall_at_64_segments':1-math.sin(math.pi/(2*QS))/(math.pi/(2*QS)),'tract_union_vs_county_polygon_symmetric_difference_km2':symdiff_km2,'county_polygon_area_outside_tract_union_km2':county_outside_tracts_km2,'tract_union_area_outside_county_polygon_km2':tracts_outside_county_km2,'area_partition_difference_km2':area_gap_km2,'UTM_vs_geodesic_spot_check_relative_difference':dist_rel_abs},
'next_action':'Inspect saved artifact layers and report the estimate as conditional and not a person-level or network-access count.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({'facilities':len(sites),'pop_total':pop_total,'lower':lo,'estimate':est,'upper':hi,'shares':[lo/pop_total,est/pop_total,hi/pop_total],'sensitivity':sensitivity,'county_tract_symdiff_km2':symdiff_km2,'county_only_km2':county_outside_tracts_km2,'tract_only_km2':tracts_outside_county_km2,'area_partition_diff_km2':area_gap_km2,'proj_check_rel':dist_rel_abs,'gpkg_layers':gpd.list_layers(out).to_dict('records'),'files':[str(x) for x in [w/'population_reach.csv',out,w/'skill_task_state.json']]},indent=2))