import os, json
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(k, os.environ.get(k))
for base in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\n',base)
 for root,dirs,files in os.walk(base):
  for f in files:
   print(os.path.relpath(os.path.join(root,f),base))
