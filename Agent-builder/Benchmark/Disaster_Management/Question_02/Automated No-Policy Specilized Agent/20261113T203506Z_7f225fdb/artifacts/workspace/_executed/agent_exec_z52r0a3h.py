import os
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR']:
 print(k,os.environ.get(k))
for root,dirs,files in os.walk(os.environ.get('AGENT_DATA_DIR','')):
 for f in files: print(os.path.join(root,f))