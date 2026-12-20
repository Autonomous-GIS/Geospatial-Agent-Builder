import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print(root,ws)
for base,ds,fs in os.walk(root):
 for f in fs:
  p=os.path.join(base,f); print(os.path.relpath(p,root),os.path.getsize(p))