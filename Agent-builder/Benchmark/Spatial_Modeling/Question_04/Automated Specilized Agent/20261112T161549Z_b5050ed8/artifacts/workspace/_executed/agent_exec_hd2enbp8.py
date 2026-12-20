import os, json
print('workspace',os.environ.get('AGENT_WORKSPACE'))
print('data',os.environ.get('AGENT_DATA_DIR'))
for root in [os.environ.get('AGENT_DATA_DIR'),os.environ.get('AGENT_WORKSPACE')]:
 print('\n',root)
 for dp,ds,fs in os.walk(root):
  if dp.count(os.sep) - root.count(os.sep)>3: ds[:]=[]
  for f in fs:
   p=os.path.join(dp,f); print(os.path.relpath(p,root),os.path.getsize(p))