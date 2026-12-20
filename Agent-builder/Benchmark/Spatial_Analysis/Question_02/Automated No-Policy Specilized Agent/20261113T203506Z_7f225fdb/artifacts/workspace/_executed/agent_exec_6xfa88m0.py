import pandas as pd, os, json
from scipy.stats import spearmanr,kendalltau
W=os.environ['AGENT_WORKSPACE']; df=pd.read_csv(os.path.join(W,'brooklyn_park_proximity_rankings.csv'))
for c in [c for c in df if c.startswith('d_')]: df[c]=pd.to_numeric(df[c],errors='coerce')
res=df[df.ntatype.astype(str)=='0'].copy()
for rep in ['centroid','inside_point']:
 for scope in ['all_city','brooklyn_only']:
  res[f'rank_{rep}_{scope}_residential53']=res[f'd_{rep}_{scope}_m'].rank(method='average',ascending=True)
res['abs_rank_change_centroid_vs_interior']=abs(res.rank_centroid_all_city_residential53-res.rank_inside_point_all_city_residential53)
res.to_csv(os.path.join(W,'brooklyn_residential_nta_park_proximity.csv'),index=False)
# key stats
stats={}
for scope in ['all_city','brooklyn_only']:
 c=res[f'd_centroid_{scope}_m']; i=res[f'd_inside_point_{scope}_m']; rc=c.rank(method='average'); ri=i.rank(method='average')
 stats[scope]={'n':len(res),'spearman_distance':float(spearmanr(c,i).statistic),'kendall_tau_distance':float(kendalltau(c,i).statistic),'median_abs_rank_change':float((rc-ri).abs().median()),'max_abs_rank_change':float((rc-ri).abs().max()),'within_5_places':int(((rc-ri).abs()<=5).sum()),'centroid_zero_count':int((c<.01).sum()),'interior_zero_count':int((i<.01).sum()),'median_abs_distance_change_m':float((c-i).abs().median()),'max_abs_distance_change_m':float((c-i).abs().max())}
# ranking results nearest/farthest lists
for rep in ['centroid','inside_point']:
 col=f'd_{rep}_all_city_m'; rankcol=f'rank_{rep}_all_city_residential53'
 print(rep,'nearest');print(res.nsmallest(6,col)[['nta2020','ntaname',col,rankcol]].round(1).to_string(index=False))
 print(rep,'farthest');print(res.nlargest(6,col)[['nta2020','ntaname',col,rankcol]].round(1).to_string(index=False))
print('stats',json.dumps(stats,indent=2))
print('largest shift');print(res.nlargest(6,'abs_rank_change_centroid_vs_interior')[['ntaname','d_centroid_all_city_m','d_inside_point_all_city_m','rank_centroid_all_city_residential53','rank_inside_point_all_city_residential53','abs_rank_change_centroid_vs_interior']].round(1).to_string(index=False))
print('scope comparison exact?', all((res[f'd_centroid_all_city_m']==res[f'd_centroid_brooklyn_only_m']).all() for _ in [1]), all((res[f'd_inside_point_all_city_m']==res[f'd_inside_point_brooklyn_only_m']).all() for _ in [1]))
state=json.load(open(os.path.join(W,'skill_task_state.json')))
state['completed_operations'].append('Restricted neighborhood interpretation to 53 ntatype=0 standard Brooklyn residential NTAs; separately excluded 16 special-use/nonresidential NTAs (park, cemetery, Navy Yard etc.) from resident-neighborhood ranking. Re-ranked within this 53-area population and compared centroid vs interior-point results.')
state['verified_evidence']['residential_ntas']=53
state['verified_evidence']['special_use_ntas_excluded']=16
state['verified_evidence']['residential_comparison_stats']=stats
state['verified_evidence']['all_city_vs_brooklyn_only_distances_identical_for_residential_points']=True
state['artifacts'].append('brooklyn_residential_nta_park_proximity.csv')
state['next_action']='Report rank stability for 53 standard residential NTAs; distinguish geometric proximity from residents access and note point-location and mapped-property limits.'
with open(os.path.join(W,'skill_task_state.json'),'w') as f:json.dump(state,f,indent=2)
