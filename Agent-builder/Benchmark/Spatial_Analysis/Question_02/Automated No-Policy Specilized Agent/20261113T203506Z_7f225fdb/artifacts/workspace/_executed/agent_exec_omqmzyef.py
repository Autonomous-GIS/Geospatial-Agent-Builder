import pandas as pd, os
n=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_park_proximity_rankings.csv'))
n=n[n.ntatype.astype(str)=='0'].copy()
for c in ['d_centroid_all_city_m','d_inside_point_all_city_m','rank_centroid_all_city','rank_inside_point_all_city']:
 n[c]=pd.to_numeric(n[c],errors='coerce')
print('zeros centroid',n[n.d_centroid_all_city_m<.01][['ntaname','d_inside_point_all_city_m','rank_centroid_all_city','rank_inside_point_all_city']].to_string(index=False))
print('zeros interior',n[n.d_inside_point_all_city_m<.01][['ntaname','d_centroid_all_city_m','rank_centroid_all_city','rank_inside_point_all_city']].to_string(index=False))
print('interior closest 8')
print(n.sort_values('d_inside_point_all_city_m')[['ntaname','d_inside_point_all_city_m','rank_inside_point_all_city']].head(10).to_string(index=False))
print('pop cov',n.total_population_estimate.sum(), n.total_population_estimate.isna().sum())