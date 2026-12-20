import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County nearest-hospital comparison

## Finding

The county-only distances can look unexpectedly large because the supplied inventory contains just **3 recorded OPEN hospital locations inside Centre County**, compared with **264 recorded OPEN Pennsylvania locations**. The three in-county records are one GENERAL ACUTE CARE, one PSYCHIATRIC, and one REHABILITATION facility; thus the literal inventory is not equivalent to a set of general acute-care hospitals. The points agree with Centre County FIPS 42027 and fall inside its supplied county polygon.

Across the county’s 41 census tracts, using Census internal-point coordinates, nearest straight-line distance averages **9.73 km** (median **5.92**, maximum **33.51**) with only in-county destinations. Searching all recorded OPEN PA locations gives **8.92 km** (median **5.92**, maximum **30.46**). The nearest facility changes for **4/41** tracts: two find a closer recorded facility in Clinton County and two in Blair County. The largest reduction is **13.21 km** (tract 42027010801: 33.51 to 20.31 km). Thus cross-county destinations explain specific long county-only distances, while most tract distances do not change; the median is unchanged.

## Method and limits

`results.csv` gives one row per tract, the selected facility IDs/counties/types, both distances, and the reduction. Origins are tract Census internal points (not population-weighted); distances are WGS84 ellipsoidal point-to-point geodesics in km. The county set uses recorded county FIPS 42027, checked against the supplied polygon; the statewide set uses state=PA and status=OPEN, with valid coordinates. No facility-type restriction was applied. This measures geometric separation, **not road distance, travel time, realized access, or service availability**. Tract means are unweighted; no tract population input was supplied. Facility status/type and inventory completeness are only as recorded and undated here. A service-specific inventory, residentially weighted origins, and routing would be needed for a practical access assessment.

Reproduce with `python analysis.py` in the provided environment (reads `AGENT_DATA_DIR`, writes `AGENT_WORKSPACE`).'''
(w/'decision_note.md').write_text(note)
state={
 "objective":"Explain Centre County, PA tract nearest-hospital distance differences comparing recorded OPEN hospitals inside the county versus all recorded OPEN PA hospitals; produce results.csv, decision_note.md, analysis.py.",
 "definitions":{"origins":"41 Centre County census tracts (STATEFP 42, COUNTYFP 027), Census internal points INTPTLAT/INTPTLON; one point per tract, not population-weighted.","county_destinations":"Records with state PA, status OPEN, county_fips 42027; all three points verified covered by supplied Centre County polygon.","state_destinations":"All records state PA and status OPEN with valid coordinates; no type filter.","metric":"Minimum WGS84 ellipsoidal geodesic distance from each tract internal point to a recorded facility point, km. Physical straight-line proximity only."},
 "inputs":[{"path":"input/hospitals.csv","date":"not supplied","units":"lat/lon coordinates; beds field not used","provenance":"local input; source column present but not independently verified"},{"path":"input/tracts_pa.gpkg","date":"not supplied","units":"EPSG:4326 coordinates","provenance":"local input; contains Census internal point coordinate fields"},{"path":"input/counties.geojson","date":"not supplied","units":"EPSG:4326","provenance":"local input; used to validate Centre County locations"}],
 "verified_evidence":{"tract_count":41,"pa_open_valid_coordinate_records":264,"centre_fips_and_polygon_valid_open_records":3,"centre_facility_types":{"GENERAL ACUTE CARE":1,"PSYCHIATRIC":1,"REHABILITATION":1},"county_only_km":{"mean":9.73,"median":5.92,"max":33.51},"all_pa_km":{"mean":8.92,"median":5.92,"max":30.46},"nearest_changed_tracts":4,"cross_boundary_nearest":{"Clinton":2,"Blair":2},"largest_reduction_km":13.205968},
 "method":"Executable Python using pandas/GeoPandas to inspect local data and pyproj.Geod WGS84 inverse geodesic distances. County-only and full-PA destination sets are directly compared per tract.",
 "artifacts":["Workspace/results.csv","Workspace/decision_note.md","Workspace/analysis.py"],
 "completed_operations":["Inspected input schemas, counts, CRS, status/type distribution and Centre County data.","Filtered PA OPEN records and Centre County FIPS records; confirmed all three county sites fall within the supplied Centre County polygon.","Computed and independently checked WGS84 geodesic nearest distances for all 41 tract internal points against both destination sets.","Validated unique tract output, nonnegative distances and county-only distance >= PA-wide distance; generated deliverables."],
 "assumptions_and_limits":["Recorded OPEN status is accepted as given; reference date and completeness are unavailable.","No hospital-type/service filter was applied, so nearest site may be psychiatric or rehabilitation rather than suitable general acute-care service.","Internal tract points are not population weighted; summaries are unweighted across tracts.","Geodesic straight-line distance does not account for roads, barriers, mode or time and is not healthcare-use or quality evidence."],
 "validation":{"tract_ids_unique":True,"results_rows":41,"county_facility_spatial_audit":"all 3 recorded Centre FIPS facilities inside Centre boundary","distance_monotonicity":"county-only nearest distance is never less than all-PA nearest distance","independent_pair_check":"passed; direct Geod inverse recomputation within 1e-9 km","script_execution":"passed"},
 "next_action":"No further action for requested comparison; practical-access conclusions require suitable service eligibility, population-weighted origins and mode-specific route data."
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(len(note.split()),'words')
print('files',[(f.name,f.stat().st_size) for f in [w/'results.csv',w/'decision_note.md',w/'analysis.py',w/'skill_task_state.json']])
