import os
for env in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(env, os.environ.get(env))
root=os.environ.get('AGENT_DATA_DIR')
for base,dirs,files in os.walk(root):
 print(base, files[:10])