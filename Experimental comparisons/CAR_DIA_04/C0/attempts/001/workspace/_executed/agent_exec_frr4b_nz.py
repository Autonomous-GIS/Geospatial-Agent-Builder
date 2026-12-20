import os
print('data',os.environ['AGENT_DATA_DIR'])
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
 for f in files: print(os.path.join(root,f))