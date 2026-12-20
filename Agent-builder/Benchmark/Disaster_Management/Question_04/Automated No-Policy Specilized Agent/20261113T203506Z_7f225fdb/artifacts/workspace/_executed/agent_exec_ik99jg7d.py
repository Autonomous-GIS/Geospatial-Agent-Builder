import os
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR']:
 print(k, os.environ.get(k))
for base in [os.environ.get('AGENT_WORKSPACE'),os.environ.get('AGENT_DATA_DIR')]:
 print('\n',base)
 for root,dirs,files in os.walk(base):
  if root.count(os.sep) - base.count(os.sep)>3: dirs[:]=[]
  for f in files: print(os.path.join(root,f))