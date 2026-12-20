import os
root=os.environ['AGENT_DATA_DIR']; print(root)
for d,_,fs in os.walk(root):
 for f in fs:
  p=os.path.join(d,f); print(os.path.relpath(p,root),os.path.getsize(p))