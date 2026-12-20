import pandas as pd,os
x=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/map_data.csv');
x['dedup_rank']=x.exact_geometry_dedup_km_sensitivity.rank(ascending=False,method='min');x['dedup_pc_rank']=x.exact_geometry_dedup_km_per_1000_sensitivity.rank(ascending=False,method='min');print('rank shifts raw', (x.raw_total_rank_high_to_low-x.dedup_rank).abs().max(), 'pc',(x.per_capita_rank_high_to_low-x.dedup_pc_rank).abs().max());
print(x.loc[x.exact_duplicate_excess_km.idxmax(),['NAME','exact_duplicate_excess_km','mapped_road_km']].to_dict())
print(x.population_2024.sum())