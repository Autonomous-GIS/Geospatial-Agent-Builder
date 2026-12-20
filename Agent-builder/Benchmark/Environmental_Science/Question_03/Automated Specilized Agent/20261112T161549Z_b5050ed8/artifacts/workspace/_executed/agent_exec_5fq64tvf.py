import os
for var in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(var, os.environ.get(var))
root=os.environ.get('AGENT_DATA_DIR')
for d in [root, os.environ.get('AGENT_WORKSPACE')]:
 print('\n',d)
 for x in os.listdir(d)[:100]: print(x)