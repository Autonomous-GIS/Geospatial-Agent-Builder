import os
for root in [os.environ.get('AGENT_DATA_DIR'),os.environ.get('AGENT_WORKSPACE')]:
 print('\n',root)
 for d,_,fs in os.walk(root):
  for f in fs[:]: print(os.path.join(d,f))