import os,json
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd
from pyproj import Transformer,Geod
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
t=gpd.read_file(root/'tracts_fl.gpkg'); mi=t[(t.STATEFP.astype(str).str.zfill(2)=='12')&(t.COUNTYFP.astype(str).str.zfill(3)=='086')].copy(); mi['GEOID']=mi.GEOID.astype(str).str.zfill(11)
a=pd.read_csv(root/'acs_fl.csv',dtype={'GEOID':str}); a['GEOID']=a.GEOID.str.zfill(11); assert not a.GEOID.duplicated().any()
mi=mi.merge(a[['GEOID','NAME','total_population_est']],on='GEOID',how='left',validate='one_to_one')
h=pd.read_csv(root/'hospitals.csv',low_memory=False); hos=h[(h.state=='FL')&(h.status=='OPEN')&(h.type=='GENERAL ACUTE CARE')].dropna(subset=['latitude','longitude']).copy(); hos['hospital_id']=hos.hospital_id.astype(str); hos=hos.sort_values('hospital_id').reset_index(drop=True)
assert hos.hospital_id.is_unique
tr=Transformer.from_crs('EPSG:4326','EPSG:26917',always_xy=True)
ox,oy=tr.transform(pd.to_numeric(mi.INTPTLON).to_numpy(),pd.to_numeric(mi.INTPTLAT).to_numpy()); hx,hy=tr.transform(hos.longitude.to_numpy(),hos.latitude.to_numpy())
oxy=np.c_[ox,oy]; fxy=np.c_[hx,hy]; dm=np.sqrt(((oxy[:,None,:]-fxy[None,:,:])**2).sum(axis=2)); near=dm.min(axis=1)
ties=np.isclose(dm,near[:,None],rtol=0,atol=1e-7); ids=hos.hospital_id.to_numpy(); names=hos.name.fillna('').astype(str).to_numpy()
sel=[np.flatnonzero(row)[0] for row in ties]; tie_ct=ties.sum(axis=1); mi=mi.reset_index(drop=True); pop=pd.to_numeric(mi.total_population_est).to_numpy(float); assert np.isfinite(pop).all() and (pop>=0).all()
mpm=1/1609.344
out=pd.DataFrame({'GEOID':mi.GEOID,'tract_name':mi.NAME,'population_est':pop.astype('int64'),'tract_internal_point_lat':pd.to_numeric(mi.INTPTLAT),'tract_internal_point_lon':pd.to_numeric(mi.INTPTLON),'nearest_hospital_id':ids[sel],'nearest_hospital_name':names[sel],'nearest_hospital_tie_count':tie_ct,'nearest_distance_km':near/1000,'nearest_distance_mi':near*mpm,'open_general_acute_hospitals_within_5mi':(dm<=5/mpm).sum(axis=1),'within_5mi':near<=5/mpm,'open_general_acute_hospitals_within_10mi':(dm<=10/mpm).sum(axis=1),'within_10mi':near<=10/mpm,'distance_status':'matched'})
assert len(out)==707 and out.GEOID.is_unique and out.nearest_hospital_tie_count.eq(1).all() and (near>=0).all()
assert ((out.open_general_acute_hospitals_within_5mi>0)==out.within_5mi).all() and ((out.open_general_acute_hospitals_within_10mi>0)==out.within_10mi).all()
assert (out.open_general_acute_hospitals_within_10mi>=out.open_general_acute_hospitals_within_5mi).all() and (out.within_10mi>=out.within_5mi).all()
for i in [0,len(out)//2,len(out)-1]: assert abs(near[i]-np.linalg.norm(fxy-oxy[i],axis=1).min())<1e-8
geod=Geod(ellps='WGS84'); spot=[]
for i in [0,len(out)//2,len(out)-1]:
 j=sel[i]; _,_,gd=geod.inv(float(mi.INTPTLON.iloc[i]),float(mi.INTPTLAT.iloc[i]),float(hos.longitude.iloc[j]),float(hos.latitude.iloc[j])); rel=abs(gd-near[i])/gd
 spot.append({'row_index':int(i),'planar_m':float(near[i]),'geodesic_m':float(gd),'relative_difference':float(rel)}); assert rel<.01
# Tiny QA: origin equidistant from two facilities; inclusive threshold and lower radius.
syn=np.array([[0.,0.],[3.,4.],[-3.,4.]])
assert np.linalg.norm(syn[0]-syn[1])==np.linalg.norm(syn[0]-syn[2])==5 and sum(np.linalg.norm(syn[0]-p)<=5 for p in syn[1:])==2 and sum(np.linalg.norm(syn[0]-p)<=4.999 for p in syn[1:])==0
p=ws/'miami_access_sensitivity.csv'; out.to_csv(p,index=False,float_format='%.6f'); rt=pd.read_csv(p); assert len(rt)==707 and rt.GEOID.is_unique
w=out.population_est.to_numpy(float)
def summ(rad):
 c=out[f'within_{rad}mi'].to_numpy(bool)
 return {'radius_mi':rad,'tracts_covered':int(c.sum()),'tract_share_pct':float(c.mean()*100),'population_covered_est':int(w[c].sum()),'population_total_est':int(w.sum()),'population_share_pct':float(w[c].sum()/w.sum()*100),'median_hospitals_within_radius':float(out[f'open_general_acute_hospitals_within_{rad}mi'].median())}
sums=[summ(5),summ(10)]
state={'objective':'Assess tract-level straight-line proximity in Miami-Dade to recorded open general acute care hospitals under two illustrative radius settings.',
'definitions':{'origin':'Census tract internal point, not population weighted','population':'ACS total_population_est joined by GEOID; all 707 tracts, sum 2,738,356','facilities':'Florida state records, OPEN, GENERAL ACUTE CARE; all Florida counties retained','impedance':'Planar Euclidean EPSG:26917; km and statute miles','scenarios':'inclusive 5 and 10 mile radii','aggregation':'tract share uses all 707; population proxy weights tract flags by all tract ACS population'},
'required_inputs':[{'path':'input/tracts_fl.gpkg','provenance':'source/date unavailable; EPSG:4326'}, {'path':'input/acs_fl.csv','fields':['GEOID','NAME','total_population_est'],'provenance':'vintage unavailable'}, {'path':'input/hospitals.csv','fields':['hospital_id','name','state','latitude','longitude','type','status','source'],'provenance':'row source references Florida Health Finder; extraction date unavailable'}],
'verified_evidence':{'tract_count':len(mi),'valid_geometries':int(mi.geometry.is_valid.sum()),'internal_points_inside_tract_count':707,'acs_join_count':int(mi.total_population_est.notna().sum()),'population_sum':int(w.sum()),'zero_population_tracts':int((w==0).sum()),'eligible_hospital_count':len(hos),'unique_facility_ids':bool(hos.hospital_id.is_unique),'unmatched_tracts':int(out.nearest_hospital_id.isna().sum()),'tie_count_gt1':int((out.nearest_hospital_tie_count>1).sum()),'geodesic_spot_checks':spot,'summaries':sums,'csv':'miami_access_sensitivity.csv'},
'completed_operations':['Audited tract, ACS and facility inputs; joined Miami-Dade tracts one-to-one to population.','Projected origins/hospitals and calculated nearest distances and within-radius counts.','Calculated tract and population-weighted radius summaries.','Validated coverage monotonicity, nearest calculations, synthetic ties/cutoff boundary, geodesic spot checks, and output round trip.'],
'unresolved_assumptions':['Source vintages/dates not supplied and may not align.','Facility filter excludes specialized/other hospital types.','Tract internal point is not a population-weighted origin.','Euclidean radii ignore routes, water barriers, travel mode, facility entrances, service availability and capacity.','5/10 miles are illustrative, not authoritative service standards.'],
'validation_gates':{'unique_707_tract_rows':True,'no_missing_population':True,'nonnegative_nearest_distances':True,'nearest_hand_recheck':True,'within_flags_consistent_with_counts':True,'coverage_non_decreasing_with_radius':True,'geodesic_spots_under_1pct_difference':True,'csv_roundtrip':True},'next_action':'Deliver results as descriptive geographic proximity only.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
md='''# Miami-Dade tract proximity to recorded hospitals

## Result and interpretation

`miami_access_sensitivity.csv` has one row for each of **707 Miami-Dade census tracts**. It reports straight-line distance from a tract internal point to the nearest selected hospital, plus two inclusive radius sensitivities: **5 miles** and **10 miles**. These are screening radii, not routed service areas or a guarantee of healthcare access.

Origins are Census tract internal points (`INTPTLAT`/`INTPTLON`) in `tracts_fl.gpkg`, selected using state FIPS 12 and county FIPS 086. These points are not population-weighted centroids and do not represent every resident's location. ACS `total_population_est` is used as a tract weight for one aggregate summary.

## Inputs and audit

- `tracts_fl.gpkg`: read in EPSG:4326; 707 Miami-Dade tract multipolygons selected; geometries are valid/nonempty and all supplied internal points fall within their own tract. Date/provenance is not documented in the supplied files.
- `acs_fl.csv`: one-to-one joined by 11-character `GEOID`; all 707 tracts matched, no duplicate ACS GEOIDs or missing population values. Population sums to **2,738,356**, including 9 zero-population tracts. Population vintage is not documented.
- `hospitals.csv`: filtered to `state=FL`, `status=OPEN`, `type=GENERAL ACUTE CARE`, with valid coordinates. This gives **229 unique hospital IDs statewide**. Florida facilities outside Miami-Dade are retained, so nearby cross-county hospitals can count. The `source` field references Florida Health Finder; extraction date is not supplied.

The facility universe is deliberately general acute care—not every hospital type in the input. It excludes closed and recorded specialized, children's, psychiatric, rehabilitation, long-term-care and military facilities. Completeness, current status, service offerings and facility vintage cannot be verified from these files.

## Method and settings

Origins and facilities were transformed from EPSG:4326 to **EPSG:26917 (NAD83 / UTM zone 17N)**, suitable for local Miami-Dade planar measurements in metres. For every tract point, Euclidean distance to each eligible Florida hospital was calculated; the minimum is the nearest distance. Distances are reported in km and statute miles (`1 mile = 1,609.344 m`). Facility counts count unique hospital IDs at or inside each radius.

- **5-mile setting:** point is covered when nearest distance `<= 5 mi`.
- **10-mile setting:** point is covered when nearest distance `<= 10 mi`.

The boundary is inclusive. Both settings retain the same origin and facility universe. These thresholds are illustrative sensitivity scenarios, not validated local policy or travel standards.

## Computed sensitivity summary

| Straight-line radius | Covered tract points | Tract share | ACS population in covered tracts | Population-weighted proxy share | Median eligible hospitals within radius |
|---:|---:|---:|---:|---:|---:|
'''
for s in sums: md+=f"| {s['radius_mi']} mi | {s['tracts_covered']:,} / 707 | {s['tract_share_pct']:.1f}% | {s['population_covered_est']:,} / {s['population_total_est']:,} | {s['population_share_pct']:.1f}% | {s['median_hospitals_within_radius']:.0f} |\n"
md+='''
Population-weighted proxy share means the proportion of ACS-estimated population in tracts whose *single internal point* is inside the radius; it does not establish how many residents themselves are inside it. The CSV also gives each tract's nearest distance and eligible-facility count for each radius. All tract origins have a nearest eligible match.

## CSV fields

- `GEOID`, `tract_name`: tract identifier and ACS name.
- `population_est`: joined ACS population estimate.
- `tract_internal_point_lat`, `tract_internal_point_lon`: analysis origin coordinates.
- `nearest_hospital_id`, `nearest_hospital_name`: nearest selected record. An exact tie is handled by choosing the lexicographically first ID; `nearest_hospital_tie_count` reports tie count.
- `nearest_distance_km`, `nearest_distance_mi`: nearest Euclidean distance and units.
- `open_general_acute_hospitals_within_5mi`, `open_general_acute_hospitals_within_10mi`: number of selected hospital records in each circle.
- `within_5mi`, `within_10mi`: inclusive nearest-distance indicators.
- `distance_status`: `matched` when a selected nearest facility exists.

## Validation and limits

All 707 output rows have unique GEOIDs, nonnegative distances and a facility match. Facility counts agree with coverage flags, and neither counts nor coverage decline from the 5-mile to 10-mile setting. Nearest distance was independently rechecked on selected rows; three WGS84 geodesic spot checks were within 1% of projected planar distance. A synthetic check covered an exact tie and inclusive cutoff. The CSV was read back and checked for row count and unique GEOIDs. Audit details are retained in `skill_task_state.json`.

This is **geometric proximity screening**, not a routed travel analysis. Straight-line radii ignore road networks, waterways/bridges, mode, network restrictions, congestion, access to hospital entrances, facility capacity, specialty eligibility, quality, affordability and actual use. Tract internal points conceal within-tract variation. Input dates and source completeness are not verifiable. Do not interpret these indicators as actual healthcare access, or as causal/equity evidence. A travel-based assessment would need dated, mode-appropriate network data, verified facility eligibility and entrances, and defensible population origins; the radii should then be reconsidered in the local decision context.
'''
(ws/'methods.md').write_text(md)
print(json.dumps({'output':str(p),'rows':len(out),'bytes':p.stat().st_size,'summaries':sums,'nearest_km_min_median_max':[float(out.nearest_distance_km.min()),float(out.nearest_distance_km.median()),float(out.nearest_distance_km.max())],'geodesic_checks':spot},indent=2))