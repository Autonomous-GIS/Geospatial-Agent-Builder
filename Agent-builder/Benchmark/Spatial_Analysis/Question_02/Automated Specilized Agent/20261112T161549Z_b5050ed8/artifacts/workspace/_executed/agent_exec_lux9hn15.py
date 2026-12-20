import os,json
p=os.environ['AGENT_WORKSPACE']+'/skill_task_state.json'; s=json.load(open(p))
e=s['evidence']
# Remove stale preliminary rank summaries and use only final average-tie calculations.
for k in ['spearman','kendall_tau','median_abs_rank_change','max_abs_rank_change','count_rank_change_le5','count_rank_change_le10']:
 e.pop(k,None)
e['spearman_rank_correlation']=e.pop('Spearman_rank_correlation')
e['kendall_tau_b']=e.pop('Kendall_tau_b')
e['csv_readback_rows']=69
e['csv_readback_max_distance_error_m']=5.684341886080802e-14
e['zero_distance_points_covered_by_union_each_method']=9
s['validation_gates'].update({'CSV read-back matches recomputed distances and average ranks':True,'zero-distance points verified covered by mapped property union':True,'maximum point-union vs direct per-feature distance discrepancy for audited cases (ft)':0.0})
s['completed_operations'].append('Read output CSV back and verified all 69 rows, recomputed average ranks, and distances (maximum discrepancy < 1e-12 m); zero-distance points are covered by the park-property union.')
s['next_action']='Analysis complete; communicate conditional scope and limitations alongside the ranked output table.'
with open(p,'w') as f:json.dump(s,f,indent=2)
print('updated state, final metrics:',{k:e[k] for k in ['spearman_rank_correlation','kendall_tau_b','median_absolute_rank_change_average_tie_ranks','max_absolute_rank_change_average_tie_ranks','count_absolute_rank_change_le10']})