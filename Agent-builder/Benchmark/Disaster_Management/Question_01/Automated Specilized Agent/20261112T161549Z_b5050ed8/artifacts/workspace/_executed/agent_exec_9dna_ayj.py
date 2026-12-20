import os
for env in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(env, os.environ.get(env))
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
 for f in files[:]:
  print(os.path.join(root,f))