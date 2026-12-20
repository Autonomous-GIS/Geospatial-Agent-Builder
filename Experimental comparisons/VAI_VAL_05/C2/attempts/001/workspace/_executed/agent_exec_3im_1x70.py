import os, pandas as pd, json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
for name in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=W/name; print(name,p.exists(),p.stat().st_size)
r=pd.read_csv(W/'results.csv'); print('rows',len(r),'columns',r.columns.tolist(),'NaNs',r.isna().sum().to_dict())
print(r[r.metric.isin(['county_population_estimate_sum','physical_monitor_site_count','monitor_site_poc_series_count','monitor_site_max_pairwise_separation','internal_point_nearest_monitor_distance_median','internal_point_population_proxy_within_10km','tract_geography_population_lower_bound_10km','tract_geography_population_upper_bound_10km','developed_land_fraction','developed_land_fraction_within_5km_site_buffers','developed_land_fraction_within_10km_site_buffers'])][['metric','value','unit']].to_string(index=False))
print('note words',len((W/'decision_note.md').read_text().split()))