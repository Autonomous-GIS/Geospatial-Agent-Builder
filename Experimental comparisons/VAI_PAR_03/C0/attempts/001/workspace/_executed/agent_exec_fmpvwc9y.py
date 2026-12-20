import os
print('data',os.environ['AGENT_DATA_DIR'])
print('workspace',os.environ['AGENT_WORKSPACE'])
for root,ds,fs in os.walk(os.environ['AGENT_DATA_DIR']):
 for f in fs: print(os.path.join(root,f))