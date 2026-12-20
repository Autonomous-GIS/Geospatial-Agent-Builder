import json, os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
s=json.loads(p.read_text())
s['required_inputs'][1]['dates_units_provenance']='WBD attribute source says Watershed Boundary Dataset, source originator NRCS and USGS; HUC12 loaddate decodes to 2024-08-15 UTC and parent HUC8 to 2024-08-16 UTC (load timestamps, not necessarily effective vintage).'
s['required_inputs'][2]['dates_units_provenance']='EPSG:26918; cell size ~10.0003 m; raster tags have no acquisition date or vertical-unit metadata.'
s['verified_evidence'].append({'finding':'HUC12 coverage under parent 02050306 is incomplete in supplied package: 39 units; area attribute sum 3551.32 km2, 55.2% of parent HUC8 area; projected geometric union covers 55.14% of projected HUC8 geometry','evidence':'spatial overlay and source areas'})
s['validation_gates'].append('Source-to-artifact audit confirms the 13 CSV/GPKG HUC12 IDs and their source area sum; parent HUC8 HUC12 coverage gap independently checked geometrically.')
s['unresolved_assumptions'].append('WBD loaddate is an ingestion/load timestamp, not a verified effective-date or source-vintage statement; DEM acquisition date and vertical units are not provided.')
p.write_text(json.dumps(s,indent=2))
print('updated')