import os
for base in [os.environ['AGENT_DATA_DIR'], os.environ['AGENT_WORKSPACE']]:
 print('\n',base)
 for root,dirs,files in os.walk(base):
  for f in files: print(os.path.join(root,f))