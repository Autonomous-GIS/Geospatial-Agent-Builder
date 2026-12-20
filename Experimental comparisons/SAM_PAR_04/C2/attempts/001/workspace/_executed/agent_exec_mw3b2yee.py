import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: roads near recorded OPEN Centre County hospitals

## Measure and method
Compared the three `hospitals.csv` records marked OPEN in Centre County, PA. The CSV’s `name` field contains “Pennsylvania,” not facility names, so facilities are identified by hospital ID and type. For each recorded point, road centerline lengths were clipped to independent 500 m and 1,000 m Euclidean circles. “Concentration” is clipped road length (km) divided by full circular-buffer area (km²), reported as km/km². Measurements use EPSG:32618 (metres). Included MTFCC classes S1100, S1200, S1400, S1500, S1630, S1640, S1730, S1740, and S1780; pedestrian walkways (S1710) and stairs (S1750) were excluded. Source coincident lines were retained in the primary results. Ranks are descending concentration (1 = highest); rank change is 1,000 m rank minus 500 m rank.

## Findings

| Hospital ID (type) | 500 m length | 500 m concentration (rank) | 1,000 m length | 1,000 m concentration (rank) | Rank change |
|---|---:|---:|---:|---:|---:|
| 19316823 (rehabilitation) | 5.651 km | 7.195 (1) | 14.831 km | 4.721 (2) | +1 |
| 20116828 (psychiatric) | 3.419 km | 4.353 (2) | 10.508 km | 3.345 (3) | +1 |
| 22916803 (general acute care) | 3.267 km | 4.159 (3) | 20.702 km | 6.590 (1) | −2 |

The general acute care hospital moves from third at 500 m to first at 1,000 m; the other two each fall one place. All buffers of a given radius have equal area, so concentration and length produce identical rankings at that radius.

## Limits and checks
These are mapped-line quantities, not measures of access, connectivity, traffic, or road completeness; hospital OPEN status is the supplied record, not independently verified. Source dates/completeness are unspecified. Exact-coincident eligible line geometries with distinct IDs were preserved (up to two extra records per buffer); a sensitivity counting each exact geometry once leaves rankings unchanged, but lowers concentrations, e.g. rehabilitation 500 m from 7.195 to 6.309 km/km². The two excluded pedestrian/stair features add 0.242 km in rehabilitation buffers and none elsewhere. Synthetic boundary-crossing accounting conserved 2,000 m; sampled projected-vs-geodesic line lengths differed by at most 0.033%.

See `results.csv` for full values and sensitivities; `analysis.py` reproduces the calculation. `analysis_diagnostics.json` contains validation details.
'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()))
state=json.loads((w/'skill_task_state.json').read_text())
state['completed_operations'] += ['Computed per-hospital clipped lengths and km/km² concentrations for 500 m and 1,000 m buffers, rank changes and sensitivity outputs. Validated nested-buffer length monotonicity, density dimensions/arithmetic, 2,000 m synthetic adjacent-zone clipping conservation, and 20-segment projected/geodesic sample comparison (maximum absolute difference 0.03233%). Exact-geometry de-dup sensitivity retained all ranks.']
state['verified_evidence_artifact_paths']=[str(w/'results.csv'),str(w/'decision_note.md'),str(w/'analysis.py'),str(w/'analysis_diagnostics.json')]
state['unresolved_assumptions'] += ['Buffers use supplied hospital coordinates and nominal full-circle area; buffer polygon approximated with 256 segments per quadrant. MTFCC filter is a documented vehicular-road interpretation; exact coincident IDs are not presumed duplicates in primary results.']
state['validation_gates']=['All 3 expected OPEN hospital records selected; local road features are LineString in EPSG:4326 and reprojected to EPSG:32618 metres.','No negative or nonfinite numeric outputs; density formula checked, and 500 m clipped length is no greater than 1,000 m per site.','Synthetic line crossing adjacent supports summed to 2,000 m; 20 local line lengths checked against geodesic distances (max absolute discrepancy 0.03233%).','Exact coincident geometry extra records and excluded pedestrian/stair line sensitivity quantified; ties/rank outputs verified.']
state['next_action']='Deliver results.csv, decision_note.md, and analysis.py; note source completeness/vintage and status verification limits.'
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
