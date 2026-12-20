import os,json
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'skill_task_state.json')
with open(p) as f:s=json.load(f)
s['verified_evidence']['additional_results']={
 'grid_mean_by_setting_ug_m3':{'min':6.092,'max':6.343},
 'five_geographic_cluster_CV':{'RMSE_range_ug_m3':[0.969,1.078],'MAE_range_ug_m3':[0.724,0.862],'fold_sizes':[40,19,8,5,15]},
 'leave_one_out_CV':{'RMSE_range_ug_m3':[0.916,0.983],'MAE_range_ug_m3':[0.743,0.791]},
 'pointwise_range_across_settings_ug_m3':{'median':0.360,'p90':0.700,'max':1.231,'share_ge_0_5':0.264,'share_ge_1':0.018},
 'base_p2_k8_grid_prediction_mean_ug_m3':6.198,
 'grid_nearest_monitor_distance_km':{'median':38.1,'p90':80.0,'max':112.7}}
s['completed_operations'] += ['Compared spatially blocked CV against leave-one-out; noted uneven geographic fold sizes and retained fold-size disclosure.','Checked grid-distance coverage and setting-specific means; kept model-setting spread separate from predictive uncertainty.']
s['next_action']='Complete concise interpretation; deliver artifacts and limits.'
with open(p,'w') as f:json.dump(s,f,indent=2)
print('updated')