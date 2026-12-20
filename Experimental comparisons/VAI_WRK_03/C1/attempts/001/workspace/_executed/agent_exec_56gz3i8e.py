import os, json, textwrap
from pathlib import Path
import pandas as pd
from shapely.geometry import shape, Point

D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(exist_ok=True)
h=pd.read_csv(D/'hospitals.csv')
pop=pd.read_csv(D/'county_population.csv')
geo=json.loads((D/'counties.geojson').read_text())
feature=next(f for f in geo['features'] if f['properties']['GEOID']=='42027')
centre=shape(feature['geometry'])
pop_row=pop[(pop.state_fips==42)&(pop.county_fips==27)]
assert len(pop_row)==1
population=int(pop_row.iloc[0].population_2024)

# Cross-check every PA record's point against county polygons, using covers so boundary points count.
pa_polys={f['properties']['GEOID']:shape(f['geometry']) for f in geo['features'] if f['properties']['STATEFP']=='42'}
pa=h[h.state.eq('PA')].copy()
spatial=[]
for r in pa.itertuples():
    p=Point(float(r.longitude),float(r.latitude))
    matches=[fips for fips,g in pa_polys.items() if g.covers(p)]
    spatial.append(matches)
pa['spatial_matches']=spatial
pa['spatial_fips']=[m[0] if len(m)==1 else '' for m in spatial]
pa['reported_fips']=pa.county_fips.astype(int).astype(str).str.zfill(5)
pa['geographic_discrepancy']=[len(m)!=1 or (len(m)==1 and m[0]!=fips) for m,fips in zip(spatial,pa.reported_fips)]
pa['is_centre_candidate']=(pa.reported_fips=='42027') | pa.spatial_fips.eq('42027')
pa['open_missing_beds']=pa.status.eq('OPEN') & pa.beds.isna()
# Account for the full Centre candidate set, statewide PA incomplete OPEN capacity rows, and all PA assignment anomalies.
ledger=pa[pa.is_centre_candidate | pa.open_missing_beds | pa.geographic_discrepancy].copy()
ledger=ledger.drop_duplicates('hospital_id')
all_pa_mismatch=int(pa.geographic_discrepancy.sum())
centre_discrepancies=int(pa.loc[pa.is_centre_candidate,'geographic_discrepancy'].sum())
centre_rows=pa[pa.is_centre_candidate]
assert len(centre_rows)==3 and centre_discrepancies==0
included=centre_rows[centre_rows.status.eq('OPEN') & centre_rows.beds.notna()]
capacity=float(included.beds.sum())
rate=capacity/population*1000

out=[]
for r in ledger.itertuples():
    target=bool(r.is_centre_candidate)
    eligible=target and r.status=='OPEN' and pd.notna(r.beds)
    flags=[]
    if target: flags.append('reported or point-in-polygon Centre candidate')
    if bool(r.open_missing_beds): flags.append('OPEN Pennsylvania record; beds missing (not imputed)')
    if bool(r.geographic_discrepancy): flags.append('reported county FIPS differs from point-in-polygon county')
    if target and pd.isna(r.beds): flags.append('Centre candidate; missing beds')
    if target and pd.isna(r.staff): flags.append('staffed-bed field missing')
    if target and not eligible: flags.append('excluded from Centre numerator')
    if not target: flags.append('diagnostic only; outside Centre estimate')
    out.append({
      'row_kind':'FACILITY','hospital_id':r.hospital_id,'name':r.name,'state':r.state,
      'reported_county':r.county,'reported_county_fips':r.reported_fips,
      'point_in_polygon_county_fips':r.spatial_fips,
      'point_county_match_count':len(r.spatial_matches),
      'geographic_discrepancy':bool(r.geographic_discrepancy),
      'status':r.status,'facility_type':r.type,'recorded_beds':r.beds,'staffed_beds_field':r.staff,
      'source_url':r.source,'audit_flags':' | '.join(flags),
      'centre_candidate':target,'included_in_centre_estimate':eligible,
      'beds_contribution':float(r.beds) if eligible else 0,
      'population_2024':population,'rate_contribution_per_1000':(float(r.beds)/population*1000) if eligible else 0.0,
      'estimate_beds_total':'','estimate_per_1000':''
    })
# Summary row makes the answer immediately usable without obscuring facility-level accounting.
out.append({
 'row_kind':'SUMMARY','hospital_id':'','name':'Centre County, Pennsylvania — recorded OPEN beds, all listed facility types',
 'state':'PA','reported_county':'Centre','reported_county_fips':'42027','point_in_polygon_county_fips':'42027',
 'point_county_match_count':'','geographic_discrepancy':False,'status':'OPEN','facility_type':'All types',
 'recorded_beds':'','staffed_beds_field':'','source_url':'hospitals.csv; counties.geojson; county_population.csv',
 'audit_flags':f'{len(centre_rows)} Centre candidate records; {int(centre_rows.beds.isna().sum())} with missing beds; {centre_discrepancies} geographic mismatches among Centre candidates; {all_pa_mismatch} PA mismatches in diagnostic rows',
 'centre_candidate':True,'included_in_centre_estimate':True,'beds_contribution':capacity,
 'population_2024':population,'rate_contribution_per_1000':rate,'estimate_beds_total':capacity,'estimate_per_1000':rate
})
cols=['row_kind','hospital_id','name','state','reported_county','reported_county_fips','point_in_polygon_county_fips','point_county_match_count','geographic_discrepancy','status','facility_type','recorded_beds','staffed_beds_field','source_url','audit_flags','centre_candidate','included_in_centre_estimate','beds_contribution','population_2024','rate_contribution_per_1000','estimate_beds_total','estimate_per_1000']
pd.DataFrame(out,columns=cols).to_csv(W/'capacity_account.csv',index=False)

note=f'''# Decision note: Centre County recorded OPEN hospital beds

**Estimate: {capacity:,.0f} recorded beds / {population:,} residents × 1,000 = {rate:.3f} beds per 1,000 residents** (2024 population denominator). This is a recorded-capacity ratio, not staffed or currently available beds, occupancy, or access.

## Inclusion and calculation

The numerator includes every Pennsylvania hospital record marked `OPEN` whose reported county FIPS is Centre (42027) **or** whose longitude/latitude falls within Centre County in `counties.geojson`; candidate records are counted once. All three candidates meet both location tests and have numeric `beds`: 260 general acute care, 105 psychiatric, and 73 rehabilitation beds (438 total). No facility-type filter was applied. The population is Centre County's `population_2024` value in `county_population.csv` (n={population:,}).

## Incomplete records and geography

No Centre candidate has a missing `beds` value; none is imputed. Each Centre record has a missing `staff` field, so the source does not establish staffed-bed capacity. To make missingness auditable, the CSV also lists all {int(pa.open_missing_beds.sum())} Pennsylvania `OPEN` records with missing `beds` as excluded diagnostic rows (not assigned to Centre unless the county test says so); they contribute zero, not an assumed zero capacity. Reported county FIPS was checked against point-in-polygon county assignment for all {len(pa)} Pennsylvania records. There are {all_pa_mismatch} discrepancies statewide, but **zero among Centre candidates**. All discrepancies are retained in the account as diagnostic-only rows; reported county alone does not override the Centre spatial test.

## Limitations

Facility record date/reference period is not supplied. `beds` is treated as recorded beds because the source does not document a more specific capacity definition; absent staffed-bed data means this must not be described as operational capacity. Results depend on listed facilities, coordinates, county boundaries, and the supplied 2024 resident population. The CSV's facility rows show inclusion decisions and contributions; its `SUMMARY` row states the final estimate.
'''
assert len(note.split())<=400, len(note.split())
(W/'decision_note.md').write_text(note)

# Standalone reproducible analysis script, using only these local inputs and stdlib/pandas/shapely.
script=r'''#!/usr/bin/env python3
"""Rebuild the Centre County hospital-bed account from the supplied local files."""
import os, json
from pathlib import Path
import pandas as pd
from shapely.geometry import shape, Point

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
HOSPITALS = pd.read_csv(DATA / "hospitals.csv")
POP = pd.read_csv(DATA / "county_population.csv")
GEO = json.loads((DATA / "counties.geojson").read_text())
TARGET = "42027"  # Centre County, Pennsylvania

feature = next(f for f in GEO["features"] if f["properties"]["GEOID"] == TARGET)
centre = shape(feature["geometry"])
pop_row = POP[(POP.state_fips == 42) & (POP.county_fips == 27)]
if len(pop_row) != 1:
    raise ValueError("Expected exactly one Centre County population row")
population = int(pop_row.iloc[0].population_2024)
pa_polys = {f["properties"]["GEOID"]: shape(f["geometry"])
            for f in GEO["features"] if f["properties"]["STATEFP"] == "42"}
pa = HOSPITALS[HOSPITALS.state.eq("PA")].copy()
all_matches = []
for row in pa.itertuples():
    point = Point(float(row.longitude), float(row.latitude))
    all_matches.append([fips for fips, polygon in pa_polys.items() if polygon.covers(point)])
pa["spatial_matches"] = all_matches
pa["spatial_fips"] = [x[0] if len(x) == 1 else "" for x in all_matches]
pa["reported_fips"] = pa.county_fips.astype(int).astype(str).str.zfill(5)
pa["geographic_discrepancy"] = [len(m) != 1 or (len(m) == 1 and m[0] != f)
                                  for m, f in zip(all_matches, pa.reported_fips)]
pa["is_centre_candidate"] = (pa.reported_fips == TARGET) | pa.spatial_fips.eq(TARGET)
pa["open_missing_beds"] = pa.status.eq("OPEN") & pa.beds.isna()
# Include targets, PA OPEN rows with unknown bed counts, and all PA county assignment anomalies.
ledger = pa[pa.is_centre_candidate | pa.open_missing_beds | pa.geographic_discrepancy].drop_duplicates("hospital_id")
candidates = pa[pa.is_centre_candidate]
if candidates.empty:
    raise ValueError("No Centre County facility candidates found")
eligible = candidates[candidates.status.eq("OPEN") & candidates.beds.notna()]
beds_total = float(eligible.beds.sum())
rate = beds_total / population * 1000

rows = []
for row in ledger.itertuples():
    target = bool(row.is_centre_candidate)
    include = target and row.status == "OPEN" and pd.notna(row.beds)
    flags = []
    if target: flags.append("reported or point-in-polygon Centre candidate")
    if row.open_missing_beds: flags.append("OPEN Pennsylvania record; beds missing (not imputed)")
    if row.geographic_discrepancy: flags.append("reported county FIPS differs from point-in-polygon county")
    if target and pd.isna(row.beds): flags.append("Centre candidate; missing beds")
    if target and pd.isna(row.staff): flags.append("staffed-bed field missing")
    if target and not include: flags.append("excluded from Centre numerator")
    if not target: flags.append("diagnostic only; outside Centre estimate")
    rows.append({
        "row_kind":"FACILITY", "hospital_id":row.hospital_id, "name":row.name, "state":row.state,
        "reported_county":row.county, "reported_county_fips":row.reported_fips,
        "point_in_polygon_county_fips":row.spatial_fips,
        "point_county_match_count":len(row.spatial_matches),
        "geographic_discrepancy":bool(row.geographic_discrepancy), "status":row.status,
        "facility_type":row.type, "recorded_beds":row.beds, "staffed_beds_field":row.staff,
        "source_url":row.source, "audit_flags":" | ".join(flags),
        "centre_candidate":target, "included_in_centre_estimate":include,
        "beds_contribution":float(row.beds) if include else 0,
        "population_2024":population,
        "rate_contribution_per_1000":float(row.beds)/population*1000 if include else 0.0,
        "estimate_beds_total":"", "estimate_per_1000":""})

rows.append({
    "row_kind":"SUMMARY", "hospital_id":"",
    "name":"Centre County, Pennsylvania — recorded OPEN beds, all listed facility types",
    "state":"PA", "reported_county":"Centre", "reported_county_fips":TARGET,
    "point_in_polygon_county_fips":TARGET, "point_county_match_count":"",
    "geographic_discrepancy":False, "status":"OPEN", "facility_type":"All types",
    "recorded_beds":"", "staffed_beds_field":"",
    "source_url":"hospitals.csv; counties.geojson; county_population.csv",
    "audit_flags":f"{len(candidates)} Centre candidates; {int(candidates.beds.isna().sum())} missing beds; "
                  f"{int(candidates.geographic_discrepancy.sum())} Centre assignment discrepancies; "
                  f"{int(pa.geographic_discrepancy.sum())} PA discrepancies statewide",
    "centre_candidate":True, "included_in_centre_estimate":True,
    "beds_contribution":beds_total, "population_2024":population,
    "rate_contribution_per_1000":rate, "estimate_beds_total":beds_total,
    "estimate_per_1000":rate})
columns=["row_kind","hospital_id","name","state","reported_county","reported_county_fips",
"point_in_polygon_county_fips","point_county_match_count","geographic_discrepancy","status",
"facility_type","recorded_beds","staffed_beds_field","source_url","audit_flags",
"centre_candidate","included_in_centre_estimate","beds_contribution","population_2024",
"rate_contribution_per_1000","estimate_beds_total","estimate_per_1000"]
account = pd.DataFrame(rows, columns=columns)
account.to_csv(OUT / "capacity_account.csv", index=False)
# Independent identities catch accidental row loss or double counting.
assert int(eligible.beds.sum()) == beds_total
assert abs(account.loc[account.row_kind.eq("FACILITY"), "beds_contribution"].sum() - beds_total) < 1e-9
assert abs(rate - beds_total / population * 1000) < 1e-12
print(f"Centre OPEN recorded beds={beds_total:g}; population={population}; rate={rate:.6f}/1,000")
print(f"Centre candidate rows={len(candidates)}; Centre geographic mismatches="
      f"{int(candidates.geographic_discrepancy.sum())}; Pennsylvania mismatches="
      f"{int(pa.geographic_discrepancy.sum())}; PA OPEN unknown beds="
      f"{int(pa.open_missing_beds.sum())}")
'''
(W/'analysis.py').write_text(script)
print('files created',[(p.name,p.stat().st_size) for p in [W/'capacity_account.csv',W/'decision_note.md',W/'analysis.py']])
print('result',capacity,population,rate,'ledger rows',len(ledger),'note words',len(note.split()),'PA mismatches',all_pa_mismatch,'missing open PA',int(pa.open_missing_beds.sum()))