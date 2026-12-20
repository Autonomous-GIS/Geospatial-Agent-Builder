import os
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(k,os.environ.get(k))
print('workspace',os.listdir(os.environ['AGENT_WORKSPACE']))
print('data',os.listdir(os.environ['AGENT_DATA_DIR']))