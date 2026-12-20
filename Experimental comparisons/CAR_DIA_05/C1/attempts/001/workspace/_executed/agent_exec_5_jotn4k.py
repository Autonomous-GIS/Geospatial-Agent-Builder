import os, pandas as pd, json
w=os.environ['AGENT_WORKSPACE']; files=['original_map.png','revised_map.png','map_data.csv','decision_note.md','analysis.py']
print({f:os.path.exists(os.path.join(w,f)) for f in files})
d=pd.read_csv(w+'/map_data.csv'); print(d.shape, d.GEOID.nunique(),d.isna().sum().sum()); print(d.loc[d.NAME.isin(['King','Pierce','Wahkiakum','San Juan','Chelan']),['NAME','raw_total_rank_high_to_low','per_capita_rank_high_to_low','mapped_road_km','road_km_per_1000_residents','exact_duplicate_excess_km']].to_string(index=False));
print('word count',len(open(w+'/decision_note.md').read().split())); print('crs refs', [l.strip() for l in open(w+'/analysis.py') if 'CRS_METRIC' in l]); print('filesize',{f:os.path.getsize(w+'/'+f) for f in files})