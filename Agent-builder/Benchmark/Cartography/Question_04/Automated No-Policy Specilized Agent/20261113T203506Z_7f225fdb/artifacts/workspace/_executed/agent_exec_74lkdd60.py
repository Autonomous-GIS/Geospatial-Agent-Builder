import os
for root in [os.environ.get('AGENT_WORKSPACE'),os.environ.get('AGENT_DATA_DIR')]:
 print('\n',root)
 for dp,ds,fs in os.walk(root):
  for f in fs:
   print(os.path.join(dp,f))