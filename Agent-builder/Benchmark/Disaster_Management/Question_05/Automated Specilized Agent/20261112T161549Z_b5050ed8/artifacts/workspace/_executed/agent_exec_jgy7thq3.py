import json, os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
s=json.loads(p.read_text())
s['verified_evidence']=[
 {'observation':'D02_regional.gpkg has 3,066 multipolygon records with FLD_ZONE, ZONE_SUBTY and DFIRM_ID; six map IDs represented. Lancaster ID 42071C has 2,056 records (210 A, 875 AE, 971 X). X includes 815 0.2% annual-chance and 156 minimal-hazard features.','source':'provided D02_regional.gpkg; inspected attributes and category counts'},
 {'observation':'The 2020 tract file has 116 Lancaster County census tracts and P1_001N counts; it is not a parcel/property inventory.','source':'provided lancaster_2020_population_tracts.gpkg; inspected schema and records'},
 {'observation':'After repairing 38 invalid Lancaster map geometries and projecting both inputs to EPSG:5070, dissolved A/AE zones cover about 216.22 km²; 214.07 km² fall within the tract coverage. 104/116 tracts have positive-area A/AE overlap; 98 have at least 1% and 21 at least 10% of tract area overlapping.','source':'computed overlay from supplied files; projected area, dissolved to avoid double-counting'},
 {'observation':'No Ida event footprint, property parcels/building inventory, property-level observations, damage records, or effective-date field are supplied.','source':'inventory/schema review of supplied files'}]
s['completed_operations'] += ['Counted flood-zone categories and map-ID coverage; distinguished mapped X subtypes.','Repaired invalid Lancaster hazard polygons, transformed to EPSG:5070, dissolved A/AE polygons, and intersected with 116 census tracts; calculated area/tract overlap metrics.','Created a screening map and per-tract overlap CSV; visually checked map title, symbology, and warning.']
s['unresolved_assumptions']=['The supplied map is described as effective, but its effective date/version is not recorded in attributes, so currency at Ida (2021) cannot be verified.','A/AE and X are used only as the provided map classes; no event-specific or parcel-level inference is justified.']
s['validation_gates']=['Pass: all tract geometries valid; repaired invalid hazard geometries before overlay; projected to equal-area EPSG:5070; dissolved zone polygons before area overlay.','Pass: mapped A/AE area within tract union reconciles with the sum of per-tract intersections (about 214.07 km²).','Fail for property flooding attribution: no event-specific inundation or property-level observations; no map effective date for 2021 comparison. Thus conclusion must remain screening/conditional.']
s['next_action']='Report that the map cannot identify actual Ida-flooded properties; present Lancaster-only mapped-zone/tract overlay as hazard screening, limitations, and required event/property evidence.'
s['verified_artifacts']=['lancaster_effective_flood_zones_screening.png','lancaster_tract_effective_A_AE_overlap.csv']
p.write_text(json.dumps(s,indent=2))
print('task state updated')