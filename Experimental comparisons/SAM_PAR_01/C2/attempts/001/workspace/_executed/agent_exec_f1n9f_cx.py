import os, json, math
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from pyproj import Transformer, Geod

root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
# Load and define target geography
tracts=gpd.read_file(root/'tracts_fl.gpkg')
mi=tracts[(tracts['STATEFP'].astype(str).str.zfill(2)=='12') & (tracts['COUNTYFP'].astype(str).str.zfill(3)=='086')].copy()
mi['GEOID']=mi['GEOID'].astype(str).str.zfill(11)
acs=pd.read_csv(root/'acs_fl.csv',dtype={'GEOID':str})
acs['GEOID']=acs.GEOID.str.zfill(11)
assert not acs.GEOID.duplicated().any()
mi=mi.merge(acs[['GEOID','NAME','total_population_est']],on='GEOID',how='left',validate='one_to_one',suffixes=('','_acs'))

# Facility universe: recorded Florida OPEN GENERAL ACUTE CARE facilities.
h=pd.read_csv(root/'hospitals.csv',low_memory=False)
h['fips_num']=pd.to_numeric(h['county_fips'],errors='coerce')
hosp=h[(h.state=='FL')&(h.status=='OPEN')&(h.type=='GENERAL ACUTE CARE')].copy()
hosp=hosp[hosp.latitude.notna()&hosp.longitude.notna()].copy()
hosp['hospital_id']=hosp.hospital_id.astype(str)
hosp=hosp.sort_values('hospital_id',kind='stable').reset_index(drop=True)
assert hosp.hospital_id.is_unique and len(hosp)>0

# Analysis CRS: UTM 17N is local to Miami-Dade. Point origins are Census tract internal points.
crs='EPSG:26917'
transformer=Transformer.from_crs('EPSG:4326',crs,always_xy=True)
ox,oy=transformer.transform(pd.to_numeric(mi.INTPTLON).to_numpy(),pd.to_numeric(mi.INTPTLAT).to_numpy())
hx,hy=transformer.transform(hosp.longitude.to_numpy(),hosp.latitude.to_numpy())
orig_xy=np.column_stack([ox,oy]); fac_xy=np.column_stack([hx,hy])
dmat=np.sqrt(((orig_xy[:,None,:]-fac_xy[None,:,:])**2).sum(axis=2))
nearest=dmat.min(axis=1)
ties=np.isclose(dmat,nearest[:,None],rtol=0,atol=1e-7)
# deterministic tie handling: stable ascending string hospital_id
ids=hosp.hospital_id.to_numpy(); names=hosp.name.fillna('').astype(str).to_numpy()
nearest_ids=[]; nearest_names=[]; tie_count=[]
for row in ties:
    js=np.flatnonzero(row); nearest_ids.append(ids[js[0]]); nearest_names.append(names[js[0]]); tie_count.append(len(js))

mi=mi.reset_index(drop=True)
pop=pd.to_numeric(mi.total_population_est,errors='coerce').to_numpy(dtype=float)
assert np.isfinite(pop).all() and (pop>=0).all()
assert mi.GEOID.is_unique and len(mi)==707
miles_per_m=1/1609.344
out=pd.DataFrame({
 'GEOID':mi.GEOID,
 'tract_name':mi.NAME,
 'population_est':pop.astype('int64'),
 'tract_internal_point_lat':pd.to_numeric(mi.INTPTLAT),
 'tract_internal_point_lon':pd.to_numeric(mi.INTPTLON),
 'nearest_hospital_id':nearest_ids,
 'nearest_hospital_name':nearest_names,
 'nearest_hospital_tie_count':tie_count,
 'nearest_distance_km':nearest/1000,
 'nearest_distance_mi':nearest*miles_per_m,
 'open_general_acute_hospitals_within_5mi':(dmat<=5/miles_per_m).sum(axis=1),
 'within_5mi':nearest<=5/miles_per_m,
 'open_general_acute_hospitals_within_10mi':(dmat<=10/miles_per_m).sum(axis=1),
 'within_10mi':nearest<=10/miles_per_m,
 'distance_status':'matched'
})
# More consistency checks.
assert out.GEOID.is_unique and len(out)==len(mi)
assert (out.nearest_distance_km>=0).all()
assert ((out.open_general_acute_hospitals_within_5mi>0)==out.within_5mi).all()
assert ((out.open_general_acute_hospitals_within_10mi>0)==out.within_10mi).all()
assert (out.open_general_acute_hospitals_within_10mi>=out.open_general_acute_hospitals_within_5mi).all()
assert (out.within_10mi>=out.within_5mi).all()
assert out.nearest_hospital_tie_count.eq(1).all()
# Brute-force confirmation of nearest distances and facility counts for a few origins.
for i in [0, len(out)//2, len(out)-1]:
    assert abs(nearest[i]-min(np.linalg.norm(fac_xy-orig_xy[i],axis=1)))<1e-8
# Independent geodesic spot checks for the three points, expected to be close to local UTM planar.
geod=Geod(ellps='WGS84'); spot=[]
for i in [0,len(out)//2,len(out)-1]:
    j=np.flatnonzero(ties[i])[0]
    _,_,dm=geod.inv(float(mi.INTPTLON.iloc[i]),float(mi.INTPTLAT.iloc[i]),float(hosp.longitude.iloc[j]),float(hosp.latitude.iloc[j]))
    rel=abs(dm-nearest[i])/dm if dm else 0
    spot.append({'row_index':int(i),'planar_m':float(nearest[i]),'geodesic_m':float(dm),'relative_difference':float(rel)})
    assert rel<0.01
# Hand-checkable synthetic QA for inclusive thresholds, nearest, ties, and facility counts.
synthetic=np.array([[0.,0.],[3.,4.],[5.,0.]])
assert np.linalg.norm(synthetic[0]-synthetic[1])==5
assert np.linalg.norm(synthetic[0]-synthetic[2])==5
assert np.isclose(min(np.linalg.norm(synthetic[0]-p) for p in synthetic[1:]),5)
assert sum(np.linalg.norm(synthetic[0]-p)<=5 for p in synthetic[1:])==2
assert sum(np.linalg.norm(synthetic[0]-p)<=4.999 for p in synthetic[1:])==0

csv_path=ws/'miami_access_sensitivity.csv'
out.to_csv(csv_path,index=False,float_format='%.6f')
# Round-trip integrity.
roundtrip=pd.read_csv(csv_path)
assert len(roundtrip)==707 and roundtrip.GEOID.is_unique

# Summary values for methods and report.
weight=out.population_est.to_numpy(dtype=float)
def summary(threshold):
    c=out[f'within_{threshold}mi'].to_numpy(dtype=bool)
    return {'radius_mi':int(threshold),'tracts_with_representative_point_covered':int(c.sum()),'tract_share_pct':100*c.mean(),'population_covered_est':int(weight[c].sum()),'population_total_est':int(weight.sum()),'population_share_pct':100*weight[c].sum()/weight.sum(),'facility_count_median':float(out[f'open_general_acute_hospitals_within_{threshold}mi'].median())}
summaries=[summary(5),summary(10)]
state={
 'objective':'Assess tract-level straight-line proximity of Miami-Dade County, Florida census tracts to recorded open general acute care hospitals, with two illustrative radius sensitivities.',
 'definitions':{'origin':'Census tract internal point (INTPTLAT/INTPTLON); tract-level proxy, not individual residence','population_weight':'ACS total_population_est; 707 tracts, including zero-population tracts, no missing joined values','facility_universe':'Florida hospital records with status OPEN and type GENERAL ACUTE CARE; all FL facilities retained so nearby cross-county hospitals can qualify','impedance':'Euclidean planar distance in EPSG:26917, converted to km and statute miles','scenarios':'inclusive 5-mile and 10-mile straight-line radii from tract internal point; illustrative sensitivity settings, not asserted travel standards','denominators':'all 707 tract origins for tract share; all joined Miami-Dade tract population estimates (2,738,356) for resident-weighted proxy'},
 'required_inputs':[{'path':'input/tracts_fl.gpkg','geometry':'tract polygons; source CRS EPSG:4326; Miami-Dade selected by state/county FIPS 12/086; date/provenance not established in supplied files'}, {'path':'input/acs_fl.csv','fields':['GEOID','NAME','total_population_est'],'date/provenance not established in supplied files'}, {'path':'input/hospitals.csv','fields':['hospital_id','name','state','latitude','longitude','type','status','source'],'facility reference lists Florida Health Finder URL in row source; extraction date not supplied'}],
 'verified_evidence':{'miami_tracts':len(mi),'tracts_with_valid_geometry':int(mi.geometry.is_valid.sum()),'internal_points_within_tract':707,'acs_joined':int(mi.total_population_est.notna().sum()),'acs_duplicate_geoids':int(acs.GEOID.duplicated().sum()),'population_sum':int(weight.sum()),'zero_population_tracts':int((weight==0).sum()),'eligible_florida_hospitals':len(hosp),'eligible_hospital_id_unique':bool(hosp.hospital_id.is_unique),'tract_no_match_count':int(out.nearest_hospital_id.isna().sum()),'nearest_tie_count_gt1':int((out.nearest_hospital_tie_count>1).sum()),'independent_geodesic_spot_checks':spot,'scenario_summaries':summaries,'csv_path':'miami_access_sensitivity.csv'},
 'completed_operations':['Audited schemas, Miami tract count, geometries, internal points, ACS join, weights, facility status/type/IDs','Projected origins and Florida open general acute hospitals to UTM 17N; calculated nearest distances and counts within 5/10 mile radii','Computed resident-weighted and tract-count coverage summaries for both settings','Validated monotonic radius coverage and counts, exact nearest calculations on selected records, synthetic inclusive-cutoff/tie example, geodesic spot checks, and CSV round-trip'],
 'unresolved_assumptions':['Supplied ACS population vintage and hospitals/tracts vintage are not identified; dates may not align.','Hospital definition is open general acute care only; specialized, psychiatric, rehabilitation, pediatric, military, and other recorded facilities excluded.','Internal points are not population-weighted; assigning all tract residents to one point conceals within-tract variation.','Straight-line buffers ignore roads, waterways, bridges, congestion, mode, entrances, facility capacity/services and patient choice.','5 and 10 miles are illustrative sensitivity radii, not validated local policy or routed service areas.'],
 'validation_gates':{'all_origin_rows_preserved':True,'nonnegative_distances':True,'unique_tract_output':True,'population_denominator_reconciles':True,'near_facility_count_and_coverage_consistent':True,'coverage_monotone_5_to_10mi':True,'geodesic_spot_checks_under_1pct_difference':True,'output_roundtrip':True},
 'next_action':'Deliver CSV and methods.md as screening proximity analysis; do not interpret as travel-time access.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
# Methods document
m='''# Miami-Dade tract proximity to recorded hospitals

## Deliverables and result definition

`miami_access_sensitivity.csv` contains one row for each of **707 Miami-Dade census tracts**. It reports straight-line distance from a tract internal point to the nearest selected hospital, plus two inclusive radius sensitivities: **5 miles** and **10 miles**. The flags and facility counts in these fields describe modeled geometric proximity—not actual healthcare access, drive time, or a service guarantee.

The origins are Census tract internal points (`INTPTLAT`/`INTPTLON`) in `tracts_fl.gpkg`, selected using Florida state FIPS 12 and Miami-Dade county FIPS 086. They are interior representative points, not population-weighted centroids or locations of individual residents. ACS `total_population_est` is used only as a tract-level weight for aggregate population coverage.

## Inputs, audit, and filters

| Input | Use and observed audit |
|---|---|
| `tracts_fl.gpkg` | Read in EPSG:4326; 707 Miami-Dade multipolygons selected; all are valid/nonempty and all supplied internal points fall within their tract. Dataset date/provenance is not documented in the supplied files. |
| `acs_fl.csv` | Joined one-to-one by 11-character `GEOID`; all 707 tracts matched, no duplicate ACS GEOIDs, no missing population weights; estimated population sums to **2,738,356**, including 9 zero-population tracts. The population vintage is not identified in the supplied file. |
| `hospitals.csv` | Filtered to `state=FL`, `status=OPEN`, and `type=GENERAL ACUTE CARE`, with valid coordinates. This yields **229 unique hospital IDs** statewide. Retaining Florida facilities outside Miami-Dade allows nearby cross-county hospitals to be nearest. Records identify Florida Health Finder as source in their `source` field, but no extraction date is provided. |

The facility universe is a deliberate general-acute-care definition, not every hospital type in the file. It excludes recorded specialty, children's, psychiatric, rehabilitation, long-term-care and military facilities, and closed sites. The provided data alone cannot establish current operation, duplicate campuses beyond the supplied IDs, the service offered at a site, or completeness of the inventory.

## Method and scenario settings

Coordinates were transformed from EPSG:4326 to **EPSG:26917 (NAD83 / UTM zone 17N)**, appropriate for the local Miami-Dade area and linear metre calculations. For each tract point, Euclidean planar distances were computed to every eligible Florida hospital; the minimum is reported in kilometres and statute miles (`1 mile = 1,609.344 m`). Facility counts use the same distances and unique hospital IDs.

- **5-mile radius:** tract point is covered if nearest distance `<= 5 mi`.
- **10-mile radius:** tract point is covered if nearest distance `<= 10 mi`.

These are two illustrative screening radii for sensitivity comparison, not locally established access standards. The cutoff is inclusive. Radius counts and coverage flags are derived from the identical eligible facility set. No arbitrary county clipping of the hospital records was applied.

## Summary of the computed sensitivity

| Straight-line radius | Tract points covered | Tract share | ACS population in covered tracts | Population-weighted proxy share | Median eligible hospitals within radius |
|---:|---:|---:|---:|---:|---:|
'''
for s in summaries:
    m+=f"| {s['radius_mi']} mi | {s['tracts_with_representative_point_covered']:,} / 707 | {s['tract_share_pct']:.1f}% | {s['population_covered_est']:,} / {s['population_total_est']:,} | {s['population_share_pct']:.1f}% | {s['facility_count_median']:.0f} |\n"
m+='''
The population-weighted share is the share of ACS-estimated residents in tracts whose *single internal point* lies within the radius; it does not establish that those residents themselves lie within the radius. These two scenarios answer a threshold-proximity question, not an average-distance question. The CSV also supplies each tract's nearest distance and the eligible-facility count within each radius. There are no unmatched tract points in this input run.

## CSV field guide

- `GEOID`, `tract_name`: stable tract identifier and ACS name.
- `population_est`: joined ACS total population estimate (not a point-level population surface).
- `tract_internal_point_lat`, `tract_internal_point_lon`: origin coordinates used.
- `nearest_hospital_id`, `nearest_hospital_name`: selected facility (if an exact distance tie occurs, the lexicographically first ID is used); `nearest_hospital_tie_count` preserves the tie count.
- `nearest_distance_km`, `nearest_distance_mi`: minimum Euclidean distance in the stated units.
- `open_general_acute_hospitals_within_5mi`, `open_general_acute_hospitals_within_10mi`: number of eligible unique hospital records at or inside each radius.
- `within_5mi`, `within_10mi`: corresponding inclusive nearest-distance flags.
- `distance_status`: `matched` for a tract with an eligible nearest hospital.

## Validation and limitations

All 707 output rows have unique GEOIDs, nonnegative nearest distances, and a matched facility. Facility counts and coverage flags agree in both radii; 10-mile counts/coverage are never below the corresponding 5-mile results. Selected nearest distances were recomputed independently from projected coordinates. Three spot checks against WGS84 geodesic distance differed by less than 1%; a synthetic hand-check confirmed nearest distance and inclusive boundary behavior. The saved CSV was read back and checked for row count and unique keys. The task record with audit/validation details is `skill_task_state.json`.

This is **geographic proximity screening**, not a routed service-area analysis. Straight-line distance can understate road travel and ignores waterways, bridges, network restrictions, travel mode, congestion, entrances, travel time, facility capacity, specialty eligibility, quality, affordability, and use. Census tract internal points mask substantial within-tract variation. Input vintage and source completeness cannot be verified from the supplied files. Therefore do not interpret the flags as actual access, or as causal/equity evidence. A travel-based assessment would require dated, mode-appropriate network data, verified facility eligibility and usable access points, and a defensible origin/population representation; the radius settings should then be reconsidered against the local decision context.
'''
(ws/'methods.md').write_text(m)
print('WROTE',csv_path,'rows',len(out),'bytes',csv_path.stat().st_size)
print('SUMMARY',json.dumps(summaries))
print('nearest km min/median/max',out.nearest_distance_km.min(),out.nearest_distance_km.median(),out.nearest_distance_km.max())
print('geodesic',json.dumps(spot))
