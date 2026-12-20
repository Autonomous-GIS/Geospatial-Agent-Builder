import os,json
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')
x=json.load(open(p));
x['inputs'][1]['WBD_loaddate_attribute_UTC']={'HUC12':'2024-08-15T06:55:45Z','HUC8':'2024-08-16T10:24:20Z'}
x['inputs'][1]['date_note']='These are the supplied layer loaddate attribute values decoded as epoch milliseconds; not independently verified product-vintage dates.'
x['inputs'][2].update({'vertical_units':'not specified','NoData':'None declared','data_vintage':'not stated in raster tags'})
x['verified_evidence']['DEM_coverage_computation']='About 81.43% of projected candidate HUC12 polygon area lies within raster footprint; calculation is geometric footprint overlap, not valid-pixel coverage.'
x['unresolved_assumptions']=x.pop('assumptions_and_limits')
json.dump(x,open(p,'w'),indent=2)
print('updated',p)