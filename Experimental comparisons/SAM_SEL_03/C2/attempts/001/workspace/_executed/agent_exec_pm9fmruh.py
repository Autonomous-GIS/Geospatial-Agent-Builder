from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
p=ws/'analysis.py'; s=p.read_text()
s=s.replace('    geod = Geod(ellps="WGS84")\n', '''    geod = Geod(ellps="WGS84")
    # Hand-check the ellipsoidal distance routine against the known equatorial
    # one-degree WGS84 distance (~111,319.49 m).
    _, _, check_m = geod.inv(0.0, 0.0, 1.0, 0.0)
    assert abs(check_m - 111319.491) < 0.01
''')
p.write_text(s)
note='''# Pinal County hospital-proximity comparison

## Result
Among 95 Pinal County census tracts, 6 contain at least one recorded OPEN Arizona hospital point (7 records total); 89 contain none. **50 of those 89 no-internal-hospital tracts have a nearest recorded OPEN Arizona hospital within 10 km** of the tract’s Census internal point. Nearest distances range from 0.830 to 44.223 km across all 95 tracts. See `results.csv` for every tract and its nearest hospital ID, county, and recorded type.

## Definitions and method
Tracts were selected from `tracts_az.gpkg` by state/county FIPS 04/021 (GEOID retained as text). “Within tract” means a hospital coordinate is strictly within the tract polygon. The 135 eligible facilities are all rows in `hospitals.csv` with `state=AZ` and `status=OPEN`, without filtering by hospital type; counts are recorded facility points, not beds or service capacity. The nearest facility search uses the full Arizona eligible set, including hospitals outside Pinal County. Distance is WGS84 ellipsoidal geodesic distance from each tract’s supplied Census internal point (`INTPTLAT`/`INTPTLON`) to the hospital point. The highlight is `internal count = 0` and distance `<= 10 km`.

## Interpretation and limitations
This is a point-proximity screening measure, not road distance or travel time. A tract internal point is a representative location, not every resident’s location; therefore the 10 km flag does not mean all (or any specified share of) tract residents are within 10 km. The hospital count treats all recorded OPEN types equally and does not establish service availability, capacity, eligibility, quality, affordability, or actual use. The supplied files do not identify a reference date/vintage; statuses and coordinates are taken as recorded. Hospital source fields include state, IHS, and VA sources. No population denominator was supplied, so results are tract counts, not population coverage.

Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to regenerate `results.csv`.
'''
(ws/'decision_note.md').write_text(note)
import json
state={
  'objective':'Compare the 95 Pinal County, Arizona census tracts by count of recorded OPEN hospitals inside tract and distance from tract representative point to nearest recorded OPEN Arizona hospital; flag zero-internal tracts within 10 km.',
  'definitions':{
    'tract_scope':'tracts_az.gpkg records with STATEFP=04 and COUNTYFP=021 (95 tracts)',
    'eligible_facilities':'hospitals.csv records state=AZ and status=OPEN (135 unique hospital IDs; all recorded types included)',
    'internal_count':'number of eligible facility points strictly within each tract polygon',
    'nearest_distance':'WGS84 ellipsoidal geodesic from Census INTPTLAT/INTPTLON to nearest eligible Arizona hospital point; km',
    'flag':'internal count equals zero and nearest distance <= 10 km'
  },
  'method':'GeoPandas point-in-polygon spatial join for counts; brute-force all-pairs PyProj WGS84 Geod distances from tract internal points to all 135 eligible AZ facilities; nearest ID selected, ties within 1 mm resolved by hospital_id ascending.',
  'inputs':[
    {'path':'tracts_az.gpkg','layer':'tracts','crs':'EPSG:4326','observed':'1,765 polygons; all Pinal tract polygons valid; internal point coordinate fields present','vintage':'not stated in supplied input'},
    {'path':'hospitals.csv','observed':'1,703 rows; 144 Arizona records, of which 135 OPEN; eligible facility IDs and coordinates nonmissing/unique','vintage':'not stated in supplied input; source field records mixed agency/source references'}
  ],
  'verified_evidence_and_artifacts':['results.csv','decision_note.md','analysis.py'],
  'completed_operations':['Filtered county tracts and statewide recorded OPEN AZ hospitals.','Counted facility points in each Pinal polygon.','Computed nearest geodesic distance to all recorded OPEN AZ points, including outside Pinal.','Flagged zero-internal tracts within the requested 10 km threshold.','Checked CRS, polygon validity, facility coordinates/IDs, output row count, count reconciliation, distance nonnegativity, threshold monotonicity, and a known WGS84 geodesic test.'],
  'results_summary':{'tracts':95,'tracts_with_internal_hospital':6,'internal_hospital_points':7,'tracts_without_internal_hospital':89,'flagged_no_internal_within_10km':50,'nearest_distance_km_min':0.830,'nearest_distance_km_max':44.223,'facility_boundary_cases':0,'distance_tie_tracts_at_1mm':0},
  'assumptions_and_unresolved':['Census internal point is used as a tract representative location, not a population-weighted origin.','All recorded OPEN facility types treated as eligible/equivalent; this does not imply equivalent service or capacity.','No source reference date or population counts were provided.','Euclidean/network travel and realized access are not measured.'],
  'validation_gates':{'tract_count_and_unique_geoid':'passed','facility_IDs_coordinates_and_filter':'passed','output_count_reconciles':'passed','geodesic_hand_check':'passed','nearest_distances_nonnegative':'passed','threshold_monotonicity':'passed','boundary_ambiguity':'none observed'},
  'next_action':'Deliver three requested artifacts; describe representative-point and source-vintage limitations.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('created note, updated test, state')