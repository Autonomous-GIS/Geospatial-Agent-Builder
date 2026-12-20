import os, shutil
print('workspace',os.environ['AGENT_WORKSPACE'],'mnt_data_exists',os.path.isdir('/mnt/data'))
print('workspace files')
for f in ['park_property_coverage_brooklyn_queens.png','park_property_coverage_brooklyn_queens.pdf','park_property_coverage_by_neighborhood.csv','skill_task_state.json']:
 p=os.path.join(os.environ['AGENT_WORKSPACE'],f);print(f,os.path.getsize(p))
