import os
for d in [os.environ.get('AGENT_DATA_DIR'),os.environ.get('AGENT_WORKSPACE')]:
 print('\n',d)
 for root,ds,fs in os.walk(d):
  for f in fs:
   print(os.path.relpath(os.path.join(root,f),d))