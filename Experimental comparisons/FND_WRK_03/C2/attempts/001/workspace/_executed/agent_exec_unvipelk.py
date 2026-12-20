from pathlib import Path
import os,pandas as pd,json
W=Path(os.environ['AGENT_WORKSPACE']); s=(W/'workflow.md').read_text(); print('nodata paragraphs');
for line in s.splitlines():
 if 'nodata' in line.lower() or 'pixel_count' in line and 'raster' in line: print(line)
tr=pd.read_csv(W/'tract_accounts.csv',dtype={'tract_geoid':str}); co=pd.read_csv(W/'county_reconciliation.csv',dtype={'county_geoid':str}); st=json.loads((W/'skill_task_state.json').read_text())
print('tract',tr.shape,tr.tract_geoid.is_unique,tr[['geometry_center_pixel_count','raster_pixel_count','raster_nodata_pixel_count']].sum().to_dict())
print('county',co.shape,co.county_geoid.is_unique,co[['direct_county_center_pixel_count','direct_county_raster_pixel_count','direct_county_nodata_pixel_count','tract_center_pixel_count_sum','tract_raster_pixel_count','tract_nodata_pixel_count_sum']].sum().to_dict())
print('totals',tr.tract_population_est.sum(),co.independent_county_population_2024.sum(),tr.developed_area_km2.sum(),co.direct_developed_area_km2.sum())
