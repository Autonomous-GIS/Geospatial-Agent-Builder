import os
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR']:
 print(k,os.environ.get(k))
for base in [os.environ.get('AGENT_WORKSPACE'),os.environ.get('AGENT_DATA_DIR')]:
 print('\n',base)
 for root,ds,fs in os.walk(base):
  depth=root[len(base):].count(os.sep)
  if depth>2: ds[:]=[]; continue
  for f in fs: print(os.path.join(root,f))