import os,json
from pathlib import Path
import pandas as pd
w=Path(os.environ['AGENT_WORKSPACE'])
md=(w/'map_methods.md').read_text()
md=md.replace('point coordinates were treated as longitude/latitude degrees as indicated by their fields and plausible Washington bounds, assigned EPSG:4326 for point construction, then transformed to EPSG:3857 (Web Mercator, used for display only; no distances or areas were measured). County polygons were reprojected from their recorded CRS to EPSG:3857.', 'the CSV has no coordinate CRS metadata. Based on the latitude/longitude field names and placement against the supplied county polygons, coordinates were interpreted as longitude/latitude degrees and provisionally assigned EPSG:4326 for point construction, then transformed to EPSG:3857 (Web Mercator, display only; no distances or areas were measured). The overlay is a plausibility check, not proof of the source datum. County polygons were reprojected from their recorded CRS to EPSG:3857.')
(w/'map_methods.md').write_text(md)
# Verify final outputs and data contract.
csv=pd.read_csv(w/'mapped_site_values.csv')
assert len(csv)==22 and csv.site_key.nunique()==22
assert csv.n_retained_daily_records.sum()==7711
assert csv.n_unique_dates.min()==73 and csv.n_unique_dates.max()==364
assert csv.mean_of_poc_means_ug_m3.min()>3.9 and csv.mean_of_poc_means_ug_m3.max()<8.4
assert 'provisionally assigned EPSG:4326' in md and 'EPSG:3857' in md
assert all((w/x).is_file() for x in ['wa_monitor_map.png','mapped_site_values.csv','map_methods.md'])
state=json.loads((w/'skill_task_state.json').read_text())
state['unresolved_assumptions']=['Source provider/version and code dictionary unavailable; durations other than exact 24-HR BLK AVG excluded because equivalence cannot be established','QA qualifiers and timestamp timezone semantics unavailable','Coordinate CRS absent in CSV; EPSG:4326 is a provisional interpretation from lon/lat field names and county alignment, not independently confirmed','Simple recorded-data mean is descriptive and not an official annual statistic']
state['validation_gates'].update({'csv_reopen_schema_check':'passed: 22 unique sites, 7,711 retained records, coverage 73–364 days, site value range checked','saved_png_visual_inspection':'passed: north-up projection, county/station context, readable scale and no legend-caption collision','artifact_consistency':'passed: methods, CSV, map statistics match selected filtered run'})
state['next_action']='Complete; deliver requested artifacts. CRS, source QA/version and duration dictionary remain unresolved limitations documented in map_methods.md.'
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('validated',[(x,(w/x).stat().st_size) for x in ['wa_monitor_map.png','mapped_site_values.csv','map_methods.md','skill_task_state.json']])
print('sites',len(csv),'records',csv.n_retained_daily_records.sum(),'range',round(csv.mean_of_poc_means_ug_m3.min(),2),round(csv.mean_of_poc_means_ug_m3.max(),2),'coverage',csv.n_unique_dates.min(),csv.n_unique_dates.max())