import pandas as pd, os, pathlib
W=os.environ['AGENT_WORKSPACE']; p=os.path.join(W,'results.csv')
df=pd.read_csv(p,dtype={'county_geoid':str,'tract_geoid':str})
print('level counts',df.level.value_counts().to_dict(),'missing tract pop/distance',df[df.level=='tract'][['tract_population_est','nearest_open_hospital_km']].isna().sum().to_dict())
print('summaries',df[df.level=='county_summary'][['county','road_km_per_km2','road_km_per_1000_county_population','tract_distance_median_km','tract_pop_pct_within_5km']].to_dict('records'))
for f in ['results.csv','decision_note.md','analysis.py']:
 q=pathlib.Path(W)/f; print(f,q.stat().st_size)
