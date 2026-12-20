import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'
s=json.loads(p.read_text())
s['artifacts']=[
 {'path':'fl_pm25_2023.png','description':'Florida 2023 mapped site annual means; 1628x1782 PNG, 220 dpi; visually inspected.'},
 {'path':'fl_pm25_2024.png','description':'Florida 2024 mapped site annual means; 1628x1782 PNG, 220 dpi; visually inspected.'},
 {'path':'mapped_sites.csv','description':'64 site-year records with annual mean, valid day/record counts, coordinates and IDs.'},
 {'path':'map_methods.md','description':'Construction, source handling, QA and interpretation limits.'}
]
s['completed_operations'] += [
 'Filtered to explicit 24-hour duration categories and calculated site-day means across POCs, then equal-day annual site means.',
 'Created mapped_sites.csv and two maps using EPSG:3086, a shared 0–10 µg/m³ sequential scale, common Florida extent and matching design.',
 'Recomputed site-year means independently from the supplied CSV and confirmed agreement; validated site-year uniqueness, day/record counts, 67 county IDs, point containment, image dimensions/DPI and color range.',
 'Inspected both final PNGs: no header/legend overlap or clipping; close-site overlap is disclosed in map and methods.'
]
s['validation_gates']={
 'join_and_key_checks':'PASS: 64 unique year-site rows; 30 sites in 2023, 34 in 2024; 29 common IDs; all county labels match by GEOID.',
 'CRS_extent_shared_scale':'PASS: supplied county CRS EPSG:4326 transformed to EPSG:3086; identical limits, YlOrRd ramp and Normalize(0,10) in both; all values within scale.',
 'CSV numeric and geometry checks':'PASS: site-level values and days/record fields reconcile with source-derived aggregation; finite values; all points within Florida county union.',
 'duration handling':'PASS: found 26,830 matched monitor/POC/date 1 HOUR and 24-HR BLK AVG pairs; one-hour duration rows omitted. Separate 24 HOUR category retained.',
 'rendered PNG visual inspection':'PASS: both final exports opened and visually inspected; 1628x1782, 220 dpi; no map/header/footer clipping.'
}
s['unresolved_assumptions'] += ['The supplied field names and units are accepted as provided; there is no local data dictionary to independently confirm operational protocols.','The two explicit 24-hour duration classes are combined as comparable daily concentration observations; no further method harmonization is possible from supplied fields.']
s['next_action']='Complete; deliver the four requested artifacts.'
p.write_text(json.dumps(s,indent=2))
print('state updated')