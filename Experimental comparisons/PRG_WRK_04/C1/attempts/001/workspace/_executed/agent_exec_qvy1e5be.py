import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',root,'WORK',ws)
for d,dirs,files in os.walk(root):
 for f in files:
  p=os.path.join(d,f); print(os.path.relpath(p,root), os.path.getsize(p))