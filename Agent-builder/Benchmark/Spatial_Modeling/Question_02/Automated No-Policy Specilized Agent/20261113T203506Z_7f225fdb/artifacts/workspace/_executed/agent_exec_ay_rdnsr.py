import os
for root in [os.environ.get('AGENT_WORKSPACE'), os.environ.get('AGENT_DATA_DIR')]:
 print('\n',root)
 if root and os.path.exists(root):
  for d,_,fs in os.walk(root):
   for f in fs[:]: print(os.path.relpath(os.path.join(d,f),root))