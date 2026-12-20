from pathlib import Path
import os, json, pandas as pd, numpy as np
W=Path(os.environ['AGENT_WORKSPACE'])
note='''# Pima County hospital-distance consistency

## Finding

For all 270 Pima County census tracts, the nearest hospital IDs were identical using UTM Zone 12N planar distance and WGS84 ellipsoidal geodesic distance (270/270; Spearman rank correlation of distances = 1.000). The UTM distances were slightly shorter: median absolute difference 1.7 m, 95th percentile 7.7 m, and maximum 17.6 m (0.04% of the corresponding geodesic distance). Thus the two methods are highly consistent for these straight-line distances; UTM is suitable for kilometre-scale reporting here, while geodesic values avoid projection distortion. No decision threshold was supplied, so this is a consistency assessment, not a threshold pass/fail judgment.

## Method and checks

Each tract is represented by its Census `INTPTLON`/`INTPTLAT` internal point (not its centroid or boundary). Facility locations are CSV longitude/latitude points whose recorded status is exactly `OPEN`. The geodesic search used all 1,604 valid OPEN records in the supplied nationwide inventory. For planar comparison, only the 153 facilities within 500 km geodesically of at least one tract point were projected; this avoids applying one local UTM CRS to a nationwide inventory. All geodesic winners were in this regional set, and the farthest tract’s geodesic nearest hospital was 107.846 km away. Coordinates were transformed from EPSG:4326 to EPSG:32612; planar units are metres, converted to kilometres. Geodesics use WGS84 and `pyproj.Geod.inv`. Ties within 1 mm are retained as sorted ID lists; none occurred.

All 270 GEOIDs were unique, tract geometries were valid, and all internal points were covered by their tract polygons. No OPEN hospital had invalid coordinates. The script also checks a known WGS84 1° baseline, distance symmetry, finite/nonnegative outputs, CRS units, and candidate coverage. Results round distances to 1 m; displayed precision is not positional accuracy.

## Limits

These are point-to-point geometric distances, not routes, travel times, population-weighted access, or proof that a listed facility is currently operating. The input files provide no explicit inventory as-of date or positional-accuracy specification. Census internal points are tract proxies, not household or hospital-entrance locations. The supplied hospital inventory, rather than an independently verified current registry, defines the facility population.
'''
(W/'decision_note.md').write_text(note)
wc=len(note.split())
# Validate deliverables
res=pd.read_csv(W/'results.csv',dtype={'GEOID':'string','projected_nearest_hospital_ids':'string','geodesic_nearest_hospital_ids':'string'})
print('words',wc,'rows',len(res),'unique geoid',res.GEOID.nunique(),'agreements',res.nearest_id_set_agrees.sum())
print('files',[(p.name,p.stat().st_size) for p in [W/'results.csv',W/'decision_note.md',W/'analysis.py']])
print('null counts',res.isna().sum().to_dict())
# Update task record
state=json.loads((W/'skill_task_state.json').read_text())
state['verified_evidence']=[
 'tracts_az.gpkg: layer tracts, EPSG:4326, 1,765 AZ tracts total; 270 selected for STATEFP=04/COUNTYFP=019; all selected geometries valid and internal points covered.',
 'hospitals.csv: 1,703 records, 1,604 exactly OPEN; all 1,604 have finite in-range coordinates; unique hospital IDs.',
 'Analysis run: 153 nearby candidate OPEN facilities within 500 km of at least one Pima internal point; every full-inventory geodesic winner included; maximum geodesic nearest distance 107.846 km.',
 'Comparison: 270/270 nearest-ID sets agree; distance Spearman rho 1.0; median absolute discrepancy 1.716 m, p95 7.675 m, max 17.642 m (max 0.04%); no ties within 1 mm.'
]
state['artifacts']=['Workspace/results.csv','Workspace/decision_note.md','Workspace/analysis.py']
state['completed_operations']=[
 'Inspected source schemas, CRS, extents, record counts, coordinate validity, and selected Pima records.',
 'Used Census internal points for tract origins; computed WGS84 inverse-geodesic nearest hospitals across all recorded OPEN records.',
 'Computed local planar nearest hospitals in EPSG:32612 over a geographically bounded regional candidate set; preserved ties and IDs.',
 'Validated CRS units, known 1-degree geodesic baseline, symmetry, output finiteness/nonnegativity, candidate completeness, tract geometry coverage, nearest identity agreement, and distance diagnostics.',
 'Wrote and validated required deliverables; decision note is under 400 words.'
]
state['unresolved_assumptions']=[
 'Hospital inventory provides no explicit as-of date; OPEN denotes recorded status, not independently verified current operation.',
 'Tract internal points are representative proxies, not population origins or facility entrances; results do not measure access, routes, travel time, or service availability.',
 'No positional accuracy or application-specific decision tolerance was supplied; reported model consistency does not establish absolute geographic accuracy.'
]
state['validation_gates']={
 'Pima selection and geometry quality':'PASS: 270 unique GEOIDs; no missing/empty/invalid geometries; 270/270 internal points covered.',
 'CRS and units':'PASS: source EPSG:4326; always-XY transform to EPSG:32612 with metre units; geodesic inputs lon/lat WGS84.',
 'Regional candidate completeness':'PASS: every full-inventory geodesic winner included in 500-km regional pool; maximum nearest geodesic distance is 107.846 km.',
 'Distance and nearest validation':'PASS: 270 finite nonnegative outputs; known baseline and symmetry pass; no ties within 1 mm; all nearest IDs agree.',
 'Output QA':'PASS: 270 unique output GEOIDs, no missing fields; note within 400-word maximum.'
}
state['next_action']='Deliver the three requested files and summarize method, result, and limitations.'
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('state updated')