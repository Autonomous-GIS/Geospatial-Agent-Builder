import os
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(k, os.environ.get(k))
for root in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\n',root)
 for d,_,fs in os.walk(root):
  for f in fs[:]: print(os.path.join(d,f))