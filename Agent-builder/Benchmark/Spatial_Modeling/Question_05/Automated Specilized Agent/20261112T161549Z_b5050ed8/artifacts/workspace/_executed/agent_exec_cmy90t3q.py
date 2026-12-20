import os
for p in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\n',p)
 if p and os.path.isdir(p):
  for f in os.listdir(p): print(f)