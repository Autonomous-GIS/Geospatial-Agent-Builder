import os
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR']:
 print(k,os.environ.get(k))
for root in [os.environ.get('AGENT_WORKSPACE'),os.environ.get('AGENT_DATA_DIR')]:
 if root and os.path.exists(root):
  print('\n',root)
  for dp,ds,fs in os.walk(root):
   for f in fs: print(os.path.join(dp,f))