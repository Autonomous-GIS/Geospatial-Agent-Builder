import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Travis County tract vulnerability screen

## Decision and results
Use the 10 tracts flagged in `results.csv` as a **relative review shortlist**, not as a finding of unmet need. The analysis covers 290 Travis County tracts. “High poverty” means tract estimated below-poverty count divided by the poverty-universe estimate is at or above the county tract 75th percentile (15.014%). “Limited proximity” means the nearest recorded OPEN hospital is at or above the 75th percentile of county tract distances (5.769 km). Both conditions are required; ties at the threshold qualify.

The 10 shortlisted tracts have estimated total population 51,633 (3.9% of the county tract total), with 10,743 estimated people below poverty among a poverty universe of 51,101 (aggregate rate 21.0%). Across all tracts, the corresponding estimates are 1,330,015 population and 142,566 below poverty among 1,304,589 (aggregate rate 10.9%). These are tract-level estimates, not exact counts of individuals. All 290 tract rows, rates, distances, nearest-facility identifiers, cutoffs and flags are in `results.csv`.

## Method, evidence and limits
`analysis.py` joins the supplied `tracts_tx.gpkg` and `acs_tx.csv` on 11-digit GEOID; validates unique/matching IDs; uses the supplied ACS poverty counts and denominator; and measures WGS84 ellipsoidal straight-line distance from each tract’s projected (EPSG:26914) representative point to the nearest facility in `hospitals.csv` whose status is OPEN and coordinates are valid. The entire supplied facility inventory is considered, not only Travis County (36 tracts’ nearest recorded facility is in another county). No hospital-type/capability, bed, network-route or travel-time filter is applied. One zero-population tract has a zero poverty denominator; its poverty rate remains missing and it cannot qualify on poverty.

The input files provide no estimate/reference date, so vintage and current operational status are unverified. Straight-line proximity is not road access; the screen says nothing about capacity, service availability, quality, or actual need. Treat it as a prioritization for follow-up, not a service-access conclusion.

## Reproduction and validation
Run `python analysis.py` (with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set) and `pytest -q test_analysis.py`. Tests cover GEOID matching, poverty-rate arithmetic and missing denominators, thresholds/flags, an outside-county nearest facility, distance behavior, and fixed dataset population/result totals. Validation: 4 tests passed.
'''
(w/'decision_note.md').write_text(note)
state={
 'objective':'Relative tract-level screening for high estimated poverty combined with limited proximity to recorded OPEN hospitals in Travis County, Texas.',
 'definitions':{'county_geoid':'48453','high_poverty':'poverty_rate >= county tract 75th percentile; rate=below_poverty_est/poverty_universe_est','limited_proximity':'nearest facility geodesic straight-line distance >= county tract 75th percentile','priority':'both flags true','distance_origin':'tract representative point constructed in EPSG:26914 and transformed to WGS84','facility_universe':'all rows in supplied hospital inventory with normalized status OPEN and valid longitude/latitude'},
 'inputs':[{'path':'AGENT_DATA_DIR/tracts_tx.gpkg','role':'Texas tract geometries','observed_crs':'EPSG:4326'},{'path':'AGENT_DATA_DIR/acs_tx.csv','role':'tract estimated total population and poverty counts/denominator','target_rows':290,'date_or_vintage':'not supplied'},{'path':'AGENT_DATA_DIR/hospitals.csv','role':'recorded hospitals and status/coordinates','eligible_open_valid':1604,'date_or_vintage':'not supplied'},{'path':'AGENT_DATA_DIR/counties.geojson','role':'provided but not required; target selected by county GEOID 48453'}],
 'method':'analysis.py; validated one-to-one GEOID join; 75th percentiles computed over county tracts; nearest by WGS84 ellipsoidal geodesic distance. Straight-line proximity only.',
 'verified_results':{'tracts':290,'poverty_rate_p75':0.1501416430594901,'distance_p75_km':5.768841360655777,'priority_tracts':10,'priority_population_est':51633,'county_population_est':1330015,'priority_below_poverty_est':10743,'priority_poverty_universe_est':51101,'nearest_outside_county_count':36},
 'artifacts':['analysis.py','test_analysis.py','results.csv','decision_note.md'],
 'completed':['Created reusable analysis module and tract-level CSV','Ran complete analysis','Ran pytest: 4 passed'],
 'assumptions_and_limits':['Relative quartile thresholds chosen because user did not specify cutoffs','No source dates/vintages supplied','All listed OPEN facility types included; no capacity/eligibility validation','Distance is ellipsoidal straight-line, not route/time','One zero denominator retained as missing rate, never imputed'],
 'validation_gates':{'unique_and_matching_GEOID':'passed; 290 target tracts','poverty_rate_denominator_arithmetic':'passed; zero denominator remains NaN','CRS_and_geographic_method':'EPSG:26914 representative points; WGS84 geodesic computed','outside_area_facility':'included; 36 tract nearest facilities outside Travis County','population_totals':'county estimate sums retained; priority subset sums verified','tests':'4 passed'},
 'next_action':'Review shortlist against current facility capability and routing/network travel times before operational decisions.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()), 'files',[(p.name,p.stat().st_size) for p in w.iterdir() if p.name in ['analysis.py','test_analysis.py','results.csv','decision_note.md','skill_task_state.json']])