import json, os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')
s=json.load(open(p))
s['method']='Project inputs to EPSG:26918; dissolve footprint; intersect with 2020 census tract polygons; estimate residents as P1_001N times overlap area divided by Census ALAND (land area, m²), assuming population uniform over tract land; test 2020-2021 public-school location points for intersection.'
s['results']['area_weighted_population_estimate']=913.1787836073909
s['assumptions']=['uniform resident distribution across tract land area','intersection area treated as land area; water within overlap is not separately removed','2020 tract population used as proxy for residents at the 2021 flood date','school point location represents school presence; count is not enrollment','boundary-touching school points counted as intersecting']
s['validation'].append('Compared polygon-area denominator result (864) with Census ALAND denominator result (~913); used ALAND as more appropriate land-area denominator. Difference indicates denominator sensitivity.')
s['unresolved'].append('No water/land mask was available to exclude water from overlap area; no 2021 population estimate or school building footprints were supplied.')
with open(p,'w') as f: json.dump(s,f,indent=2)
print('updated',p,'estimate',s['results']['area_weighted_population_estimate'])