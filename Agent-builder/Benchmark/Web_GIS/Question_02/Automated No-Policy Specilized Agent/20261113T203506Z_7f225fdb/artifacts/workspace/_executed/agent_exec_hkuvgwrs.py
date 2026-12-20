import os, json
for env in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(env, os.environ.get(env))
for d in [os.environ.get('AGENT_WORKSPACE'),os.environ.get('AGENT_DATA_DIR')]:
 print('\n',d)
 if d and os.path.exists(d):
  for root,dirs,files in os.walk(d):
   print(root, files[:30]);
   if root.count(os.sep)-d.count(os.sep)>=2: dirs[:] = []
