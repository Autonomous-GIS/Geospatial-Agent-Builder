import os, pandas as pd, geopandas as gpd, json, subprocess, sys, numpy as np
w=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
for f in ['analysis.py','results.csv','decision_note.md','skill_task_state.json']:
 p=os.path.join(w,f); print(f,os.path.exists(p),os.path.getsize(p))
print('\nNOTE\n',open(os.path.join(w,'decision_note.md')).read())
print('\nSCRIPT HEAD')
print('\n'.join(open(os.path.join(w,'analysis.py')).read().splitlines()[:100]))
r=pd.read_csv(os.path.join(w,'results.csv'),dtype={'GEOID':str}); print('\nrows',r.shape,'columns',r.columns.tolist(),'tail',r.tail(2).to_dict('records'))
print('state valid',json.load(open(os.path.join(w,'skill_task_state.json')))['validation_gates'])