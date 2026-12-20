import os
for env in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(env, os.environ.get(env))
root=os.environ.get('AGENT_DATA_DIR')
for d,_,fs in os.walk(root):
 for f in fs:
  print(os.path.join(d,f))