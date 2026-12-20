import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('data',root,'workspace',ws)
for dp,ds,fs in os.walk(root):
 for f in fs:
  p=os.path.join(dp,f); print(os.path.relpath(p,root), os.path.getsize(p))