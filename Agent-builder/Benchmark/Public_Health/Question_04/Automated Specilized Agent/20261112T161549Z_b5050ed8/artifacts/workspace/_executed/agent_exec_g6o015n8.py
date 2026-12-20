import os
for d in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\nDIR',d)
 for root,dirs,files in os.walk(d):
  depth=root.replace(d,'').count(os.sep)
  if depth>2: dirs[:] = []
  for f in files: print(os.path.join(root,f))