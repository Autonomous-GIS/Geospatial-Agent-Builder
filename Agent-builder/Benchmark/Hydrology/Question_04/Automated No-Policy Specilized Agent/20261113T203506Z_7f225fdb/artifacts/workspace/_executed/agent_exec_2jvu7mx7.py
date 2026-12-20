import os
for key in ['AGENT_DATA_DIR','AGENT_WORKSPACE']:
 print(key,os.environ.get(key))
root=os.environ['AGENT_DATA_DIR']
for dp,ds,fs in os.walk(root):
 for f in fs: print(os.path.join(dp,f))