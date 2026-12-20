import os,json
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')
s=json.load(open(p)); s['validation'] += ['Reopened generated GeoPackage: 163 unique grid features, EPSG:4326, no missing p=2,k=8 estimates or local spread values. Corrected spread fields to distinguish the 15 local settings from all 20 settings including k=87. Reconciled reported local spread and LOOCV ranges against saved outputs.']
s['artifacts']=['pm25_idw_sensitivity_cv.csv','pm25_idw_sensitivity.gpkg (contains local_setting_range/local_setting_sd over 15 local configs, plus all_settings_range/all_settings_sd over 20 configs)']
s['completed'].append('Re-read and validated outputs; corrected ambiguous sensitivity fields in GeoPackage.')
json.dump(s,open(p,'w'),indent=2)
print('updated',p)
print('workspace',os.environ['AGENT_WORKSPACE'])