import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd
out=Path(os.environ['AGENT_WORKSPACE'])
csv=pd.read_csv(out/'monitored_counties_2024.csv')
gpkg=gpd.read_file(out/'monitored_counties_2024.gpkg',layer='monitored_counties_2024')
print('csv rows',len(csv),'gpkg rows',len(gpkg),'crs',gpkg.crs,'valid',gpkg.geometry.is_valid.all())
print('ranks',csv.rank_peak_daily_mean.tolist(),'same order gpkg',gpkg.rank_peak_daily_mean.tolist())
print('csv vs gpkg county match',csv.county_fips.tolist()==gpkg.county_fips.tolist())
print('top values',csv[['county_name','peak_daily_mean_ug_m3','peak_date_local','peak_sample_duration']].head(5).to_dict('records'))
print('duplicate GEOIDs',csv.geoid.duplicated().sum(),'null maxima',csv.peak_daily_mean_ug_m3.isna().sum())
# verify duration sensitivity for highest 5; primary ranks same block avg
print('top5 delta max vs blk', (csv.head(5).peak_daily_mean_ug_m3-csv.head(5).max_24hr_block_avg_ug_m3).round(6).tolist())
state=json.loads((out/'skill_task_state.json').read_text()); state['validation_gates']['output_readback_pending']=False; state['validation_gates']['readback']={'csv_rows':len(csv),'gpkg_rows':len(gpkg),'csv_gpkg_order_match':csv.county_fips.tolist()==gpkg.county_fips.tolist(),'geometries_valid':bool(gpkg.geometry.is_valid.all()),'crs':str(gpkg.crs),'unique_geoid':bool(csv.geoid.is_unique),'top5_stable_vs_24hr_block_ranks':bool(csv.head(5).county_fips.tolist()==csv.sort_values('max_24hr_block_avg_ug_m3',ascending=False).dropna(subset=['max_24hr_block_avg_ug_m3']).head(5).county_fips.tolist())}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
