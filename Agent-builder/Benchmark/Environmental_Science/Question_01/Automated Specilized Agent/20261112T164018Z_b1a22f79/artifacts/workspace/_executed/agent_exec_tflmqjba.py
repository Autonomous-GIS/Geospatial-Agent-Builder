import os,json
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')
with open(p) as f: d=json.load(f)
d['validation_gates'].append('Input/artifact audit passed for geometry and IDs: all monitor and screening features are valid points in EPSG:4326, IDs are unique, monitor geometry coordinates equal latitude/longitude attributes, all 87 monitor state prefixes agree with candidate CSV state names, and per-location nearest-site IDs/distances reproduce within CSV rounding.')
d['completed_operations'].append('Audited saved nearest-monitor CSV against input layers; nearest-site IDs and distances reproduce (maximum discrepancy about 0.005 km from two-decimal rounding). Confirmed 162/163 screen points lie inside the monitor convex hull; this is only geometric containment, not a coverage adequacy test.')
with open(p,'w') as f: json.dump(d,f,indent=2)
print('updated',p,'size',os.path.getsize(p))