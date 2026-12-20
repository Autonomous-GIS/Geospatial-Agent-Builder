import os
for d in [os.environ.get('AGENT_DATA_DIR'),os.environ.get('AGENT_WORKSPACE')]:
 print('\nDIR',d)
 for root,dirs,files in os.walk(d):
  if root.count(os.sep)-d.count(os.sep)>2: dirs[:]=[]
  for f in files: print(os.path.join(root,f))