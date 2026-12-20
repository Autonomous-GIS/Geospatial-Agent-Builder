import os
print('workspace',os.environ.get('AGENT_WORKSPACE')); print('data',os.environ.get('AGENT_DATA_DIR'))
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
 print(root, files[:20])