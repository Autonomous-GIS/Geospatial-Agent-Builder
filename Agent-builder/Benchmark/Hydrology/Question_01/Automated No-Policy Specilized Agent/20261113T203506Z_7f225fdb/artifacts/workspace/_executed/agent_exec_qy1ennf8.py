import os
for key in ['AGENT_DATA_DIR','AGENT_WORKSPACE']:
 print(key,os.environ.get(key))
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
 for f in files: print(os.path.join(root,f))