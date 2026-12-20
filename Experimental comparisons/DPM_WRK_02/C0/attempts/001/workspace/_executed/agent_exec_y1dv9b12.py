import os
for env in ['AGENT_DATA_DIR','AGENT_WORKSPACE','AGENT_PROJECT_ROOT']:
 print(env,os.environ.get(env))
for root,ds,fs in os.walk(os.environ['AGENT_DATA_DIR']):
 print(root, fs[:20])