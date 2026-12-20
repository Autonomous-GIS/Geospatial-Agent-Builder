import os
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(k,os.environ.get(k))
for d in [os.environ.get('AGENT_WORKSPACE'),os.environ.get('AGENT_DATA_DIR')]:
 print('\n',d)
 for root,dirs,files in os.walk(d):
  level=root.replace(d,'').count(os.sep)
  if level>2: dirs[:]=[]
  for f in files: print(os.path.join(root,f))