import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print(root,ws)
for d in [root,ws]:
 print('\n',d)
 for r,ds,fs in os.walk(d):
  for f in fs:
   p=os.path.join(r,f); print(os.path.relpath(p,d),os.path.getsize(p))