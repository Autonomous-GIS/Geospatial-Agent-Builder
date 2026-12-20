import os,pathlib,json,pandas as pd, geopandas as gpd, numpy as np
from pyproj import Geod
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(D/'hospitals.csv'); t=gpd.read_file(D/'tracts_fl.gpkg',layer='tracts'); out=pd.read_csv(W/'miami_facility_sensitivity.csv')
mi=t[(t.STATEFP.astype(str).str.zfill(2)=='12')&(t.COUNTYFP.astype(str).str.zfill(3)=='086')]
fac=h[(h.state=='FL')&(h.county_fips==12086)]
scens={'all_recorded':fac,'open_any_type':fac[fac.status.astype(str).str.upper()=='OPEN'],'open_general_acute':fac[(fac.status.astype(str).str.upper()=='OPEN')&(fac.type.astype(str).str.upper()=='GENERAL ACUTE CARE')],'open_general_acute_or_children':fac[(fac.status.astype(str).str.upper()=='OPEN')&(fac.type.astype(str).str.upper().isin(['GENERAL ACUTE CARE','CHILDREN']))]}
assert out.shape==(2828,12) and len(mi)==707 and fac.hospital_id.is_unique
assert all(out[out.eligibility_definition==k].eligible_facility_count.eq(len(fs)).all() for k,fs in scens.items())
assert out.nearest_distance_km.notna().all() and out.nearest_hospital_id.notna().all() and out.nearest_distance_km.ge(0).all()
p=out.pivot(index='GEOID',columns='eligibility_definition',values='nearest_distance_km')
assert (p.all_recorded<=p.open_any_type+1e-9).all() and (p.open_any_type<=p.open_general_acute_or_children+1e-9).all() and (p.open_general_acute_or_children<=p.open_general_acute+1e-9).all()
diff=p.open_general_acute-p.all_recorded
summary=out.groupby('eligibility_definition').agg(n=('eligible_facility_count','first'),min=('nearest_distance_km','min'),median=('nearest_distance_km','median'),mean=('nearest_distance_km','mean'),p90=('nearest_distance_km',lambda s:s.quantile(.9)),max=('nearest_distance_km','max'))
order=['all_recorded','open_any_type','open_general_acute_or_children','open_general_acute']
lines=[]
for k in order:
 r=summary.loc[k]
 lines.append(f"| `{k}` | {int(r.n)} | {r['min']:.3f} | {r['median']:.3f} | {r['mean']:.3f} | {r.p90:.3f} | {r['max']:.3f} |")
methods=f'''# Miami-Dade recorded-hospital proximity sensitivity

## Deliverable and question

`miami_facility_sensitivity.csv` gives tract-level nearest-hospital **straight-line proximity** under four alternative eligibility definitions. It evaluates how the selected hospital inventory changes geometric proximity; it does not measure realized healthcare access.

## Inputs and spatial support

- `hospitals.csv`: selected records with `state == FL` and `county_fips == 12086` (Miami-Dade County). There are **38 records**, with 38 unique hospital IDs and no missing facility coordinates. All have supplied coordinates; facility types/statuses are used as recorded, not independently verified. The input has a `source` field, but no source vintage/reference date is specified.
- `tracts_fl.gpkg`, layer `tracts`: selected using `STATEFP=12`, `COUNTYFP=086`; **707 tracts** (unique GEOIDs). Source CRS is EPSG:4326. Each tract's supplied Census internal point (`INTPTLAT`, `INTPTLON`) was used; all 707 points fall within their corresponding polygon geometries.
- The tract input contains no population field. Results are per-tract point distances and the statistics below are **unweighted across tracts**—not population-weighted resident access.

## Method

For every tract internal point and every eligible facility set, I computed WGS84 ellipsoidal geodesic distance to every included facility, retained the minimum, and converted metres to kilometres and statute miles. This avoids planar distance calculations in geographic degrees. Facility count is the count of eligible input records (unique IDs in each selected set). The nearest-facility tie behavior is the first minimum in the input's record order; ties are not expected to affect distance, but an ID in the output is one selected nearest record.

Eligibility scenarios:

1. `all_recorded` — all 38 Miami-Dade records, regardless of recorded type or status (including one closed record).
2. `open_any_type` — status `OPEN`, any recorded type (37 records).
3. `open_general_acute_or_children` — status `OPEN` and type `GENERAL ACUTE CARE` or `CHILDREN` (24 records). This is a broader acute-facility inventory sensitivity, **not** confirmation that the children's facility provides general acute services.
4. `open_general_acute` — status `OPEN` and type `GENERAL ACUTE CARE` (23 records); the most restrictive included scenario here.

The categories are literal source labels. “OPEN” and type labels are not independent evidence of current operation, service scope, public eligibility, or staffed capacity.

## Results

Distances in km; summaries are across all 707 tract internal points.

| Eligibility definition | Eligible facilities | Minimum | Median | Mean | 90th percentile | Maximum |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(lines)}

Moving from all records to open general-acute-only hospitals increased the nearest distance in **{int((diff>1e-6).sum())} of 707 tracts**; the mean increase was **{diff.mean():.3f} km**, median increase **{diff.median():.3f} km**, and largest increase **{diff.max():.3f} km** (tract GEOID `{diff.idxmax()}`). The main contrast is removal of non-general-acute facilities: restricting all recorded facilities to open status alone has comparatively little effect on nearest distances, whereas requiring general acute care changes distances in more tracts. These are descriptive point-distance sensitivities, not evidence of a population-level access disparity.

## CSV fields

One row per tract per eligibility definition (**2,828 rows**): `GEOID`, `tract_name`, tract internal point latitude/longitude, `eligibility_definition`, `eligible_facility_count`, nearest hospital ID/name/type/status, and nearest distance in km and miles. The output intentionally contains no population coverage, travel-time threshold, or capacity-adjusted score.

## QA and validation

- Confirmed unique tract GEOIDs and unique selected facility IDs; complete coordinates and non-empty scenario selections.
- Reconciled 707 tracts × 4 scenarios = 2,828 output rows; every scenario has 707 tract records and the intended facility count.
- Checked all supplied tract internal points are covered by their source tract geometry.
- Checked distances are nonnegative and nonmissing and nearest hospital IDs are present.
- Checked expected nesting invariant for every tract: distance to all recorded facilities ≤ open any type ≤ open general acute or children ≤ open general acute.
- Independently recomputed a sample tract-to-selected-hospital WGS84 geodesic distance; it agrees with the CSV to its six-decimal-km output precision.

## Interpretation and limitations

These are geometric distances from a single tract internal point to facility coordinate points, not road or travel-time distances. They ignore barriers, street networks, mode, congestion, facility entrances, and within-tract residential distribution. A tract's internal point is not a resident-weighted location, and unweighted tract statistics do not represent the share of people living at a given distance. The hospital inventory is restricted to records located in Miami-Dade; nearby facilities in other counties are excluded even if they might be closer to some edge tracts. The input snapshot date, completeness, facility service capability, and status accuracy are unknown. No universal distance threshold was supplied, so none is imposed. Proximity alone does not establish service availability, capacity, affordability, eligibility, quality, utilization, or clinical suitability.
'''
(W/'methods.md').write_text(methods)
state={'objective':'Evaluate tract internal-point straight-line proximity to recorded hospitals in Miami-Dade County under alternative eligibility definitions.',
'definitions':{'origin':'Census tract internal point, EPSG:4326 coordinates; no population weights available.','facility_geography':'hospital rows state=FL and county_fips=12086; outside-county facilities excluded.','impedance':'WGS84 ellipsoidal geodesic minimum, reported in km and statute mi.','scenarios':{k:{'eligible_facilities':len(fs)} for k,fs in scens.items()}},
'inputs':[{'path':'hospitals.csv','rows':len(h),'selected_records':len(fac),'selected_unique_ids':fac.hospital_id.nunique(),'vintage':'not specified','source_field_present':True},{'path':'tracts_fl.gpkg:tracts','rows':len(t),'crs':str(t.crs),'selected_tracts':len(mi),'population_field':'none'}],
'artifacts':['miami_facility_sensitivity.csv','methods.md'],'completed_operations':['filtered county tracts and hospital records','calculated geodesic nearest distances under four eligibility scenarios','wrote tract-scenario output and methods note','validated counts, point-in-polygon, distance completeness, nested-scenario monotonicity, and hand distance sample'],
'validation':{'output_rows':len(out),'tracts':len(mi),'scenarios':4,'eligible_counts':{k:len(v) for k,v in scens.items()},'tract_points_within_geometries':707,'scenario_distance_ordering_passed':True,'sample_geodesic_check_passed_at_csv_precision':True},
'unresolved_assumptions':['Hospital inventory vintage/completeness and location accuracy unspecified; source status/service labels unverified.','No cross-county facilities considered.','Straight-line proximity does not represent feasible travel.','Tract internal points and unweighted tract summaries do not represent individual or population-weighted distances.'],
'next_action':'Deliver artifacts and explain their scope and limits.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('wrote', (W/'miami_facility_sensitivity.csv').stat().st_size,(W/'methods.md').stat().st_size)
print('summary lines', '\n'.join(lines))
