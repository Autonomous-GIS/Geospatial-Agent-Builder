import os,json,csv
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: 2024 PM₂.₅ sites and land-cover context

## What is mapped
The coordinated maps show four distinct King County site locations (site_num 30, 57, 69, 80) with recorded 2024 data. The monitor map colors and labels each point by the arithmetic mean of its selected 24-hour block-average (`24-HR BLK AVG`) PM₂.₅ records, in the input units, `Micrograms/cubic meter (LC)`. The CSV gives the selected POC, coordinates, record count, date span, mean, median, minimum and maximum. All selected streams span 2024-01-01–2024-12-31; counts are 353, 356, 348 and 335, respectively.

## Selection and spatial support
The input contains 2,991 King County 2024 records spanning hourly and 24-hour durations and multiple POCs. For comparability, the maps use one near-daily `24-HR BLK AVG` POC per site (30/5, 57/5, 69/5, 80/8; 1,392 records total), excluding 1-hour and sparse `24 HOUR` records. POCs are channels, not additional places. These means summarize available observations; they are not complete-day coverage guarantees, regulatory design values, or estimates for all of 2024. Map points are the only PM₂.₅ values shown. Blank locations indicate no mapped monitor, not clean air or zero pollution; no interpolation is performed.

Both maps use EPSG:5070 and the same regional extent. The land-cover raster is 30 m with NoData code 0. Its embedded metadata does not identify product/year or provide a legend. Codes are therefore interpreted as standard NLCD-style classes and grouped as shown: developed 21–24; forest 41–43; water/ice 11–12; barren/shrub/grass 31/52/71; pasture/crops 81–82; wetlands 90/95. This legend is an explicit coding assumption, not source-verified metadata. Land cover provides surface context only; it is not air-quality evidence.
'''
(W/'decision_note.md').write_text(note)
# Update inspectable task record with completion and validation details.
state=json.loads((W/'skill_task_state.json').read_text())
state['completed_operations'] += [
 'Created and visually inspected both coordinated EPSG:5070 maps; corrected rasterio-to-matplotlib extent ordering and verified raster categories align spatially with Seattle/monitor sites.',
 'Exported one row per site with the values displayed on the map; checked 4 unique site_num locations and 1,392 selected 24-HR BLK AVG observations.',
 'Documented the filtering rule, source-unit values, categorical legend assumption, NoData treatment, unmonitored areas, and interpretation limits.'
]
state['validation_gates']={
 'site_ids_vs_source':'PASS: source King County 2024 has site_num 30,57,69,80; one mapped point per site, using one selected POC each.',
 'coordinates_and_crs':'PASS: site rows converted from WGS84 to EPSG:5070; county polygons reprojected to EPSG:5070; landcover input EPSG:5070; same extent used on maps.',
 'landcover_legend_nodata':'PASS WITH ASSUMPTION: observed raster classes grouped by standard NLCD-style code meanings; raster nodata=0 masked, not a class; input metadata lacks source/year/legend.',
 'gap_interpretation':'PASS: PM₂.₅ shown as point-only symbols; notes explicitly say unsampled areas are not inferred or interpolated.',
 'values_reconciliation':'PASS: CSV/site labels agree; site means from 24-HR BLK AVG records; row counts 353,356,348,335 (total 1,392).'
}
state['next_action']='Deliver requested files; analysis complete subject to stated land-cover legend and monitor-record limitations.'
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note words',len(note.split()))
print('deliverables:')
for name in ['monitor_map.png','landcover_context_map.png','mapped_values.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=W/name;print(name,p.stat().st_size)
print('csv:')
print((W/'mapped_values.csv').read_text())
