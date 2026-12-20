import os, json
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(k,os.environ.get(k))
root=os.environ.get('AGENT_DATA_DIR')
for dp,ds,fs in os.walk(root):
 for f in fs:
  print(os.path.join(dp,f))