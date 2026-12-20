from pathlib import Path
import os, json
ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
state={
 "objective":"For every Arizona census tract, assign the nearest recorded OPEN hospital and diagnose distance/origin/candidate-universe sensitivity.",
 "definitions":{"origin":"Census tract internal point from INTPTLAT/INTPTLON attributes (WGS84; degrees).","destination_universe":"Every row in supplied hospitals.csv with normalized status OPEN; all supplied states retained.","distance":"WGS84 ellipsoidal geodesic point-to-point straight-line distance, reported in km.","output":"One row per tract; nearest hospital ID/name and distance, plus runner-up and tie count."},
 "inputs":[{"path":"input/tracts_az.gpkg","observed":"1,765 polygons, EPSG:4326, 1,765 unique GEOIDs; all state FIPS 04; valid non-null geometry; Census internal points available."},{"path":"input/hospitals.csv","observed":"1,703 rows; 1,604 OPEN across five states; 135 OPEN Arizona facilities; unique IDs, no null coordinates."}],
 "selected_method":"PyProj WGS84 Geod.inv direct distance to every eligible hospital for each tract internal point; no spatial-index shortcut; deterministic lexical ID tie break within 1e-6 m.",
 "verified_evidence":{"observations":["All tract internal points lie within their polygon.","Nearest assignment across all supplied OPEN facilities equals Arizona-OPEN-only assignment for all 1,765 tracts.","Planar EPSG:5070 yields four changed nearest assignments; ellipsoidal calculation is retained.","Projected-geometry centroid origins change 25 assignments; internal point is retained as the documented origin.","Spherical Haversine changes one assignment (GEOID 04013104205), illustrating near-tie sensitivity."],"artifacts":[]},
 "completed_operations":["Input schema, geometry, IDs, status, coordinate extents and candidate counts inspected.","Independent metric/proxy/candidate-universe comparisons computed."],
 "unresolved_assumptions":["No source vintage/date supplied; OPEN means status at the file snapshot, not current operational status.","The provided hospital file has records from only AZ, TX, FL, PA, WA. Nearby facilities in unrepresented states cannot be assessed.","Straight-line distance does not represent road travel, service capability, capacity, or facility-level quality."],
 "validation_gates":{"unique_tracts":True,"valid_inside_internal_points":True,"nonempty_open_facilities":True,"stable_facility_ids":True,"geodesic_vs_independent_method_checked":True,"tests":"pending"},
 "next_action":"Create reusable analysis and tests, run them, then save the requested deliverables."
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
