import os, json
for env in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(env, os.environ.get(env))
root=os.environ.get('AGENT_DATA_DIR')
for d in [root, os.environ.get('AGENT_WORKSPACE')]:
 print('\n',d)
 for dirpath,_,files in os.walk(d):
  for f in files:
   print(os.path.join(dirpath,f))
