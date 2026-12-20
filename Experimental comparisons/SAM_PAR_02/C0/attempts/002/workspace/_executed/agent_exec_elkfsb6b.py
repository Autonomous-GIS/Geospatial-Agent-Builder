import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',root); print('WORKSPACE',ws)
for r,d,fs in os.walk(root):
 for f in fs:
  p=os.path.join(r,f); print(os.path.relpath(p,root),os.path.getsize(p))