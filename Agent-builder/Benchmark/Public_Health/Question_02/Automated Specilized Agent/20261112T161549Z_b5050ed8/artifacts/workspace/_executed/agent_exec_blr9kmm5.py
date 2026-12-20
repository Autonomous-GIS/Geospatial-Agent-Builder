import os, json
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(k, os.environ.get(k))
root=os.environ['AGENT_DATA_DIR']
for dp,ds,fs in os.walk(root):
 for f in fs:
  print(os.path.relpath(os.path.join(dp,f),root))