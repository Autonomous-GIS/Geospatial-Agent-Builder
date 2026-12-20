import os,json,numpy as np,pandas as pd
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'skill_task_state.json')
s=json.load(open(p)); s['completed_operations'].append('Visually inspected the rendered PNG for readable legend/title, monitor overlay, coherent grid pattern, and highlighted maxima.') if 'completed_operations' in s else None
s['completion_status']='Complete; screening map and tabular estimates generated and checked.'
s['summary_results']={'grid_estimate_min_ug_m3':4.6096601534265105,'grid_estimate_median_ug_m3':6.26093161,'grid_estimate_mean_ug_m3':6.315579457138518,'grid_estimate_max_ug_m3':9.156000884383518,'highest_grid_id':'G0090','highest_grid_coordinate_lat_lon':[40.078583,-76.128810],'second_grid_id':'G0126','second_grid_estimate_ug_m3':8.881563,'second_coordinate_lat_lon':[40.084078,-74.965695],'third_grid_id':'G0080','third_grid_estimate_ug_m3':8.093281,'third_coordinate_lat_lon':[40.433713,-76.524451]}
s['next_action']='Deliver artifacts and conditional interpretation.'
with open(p,'w') as f:json.dump(s,f,indent=2)
print('state saved')