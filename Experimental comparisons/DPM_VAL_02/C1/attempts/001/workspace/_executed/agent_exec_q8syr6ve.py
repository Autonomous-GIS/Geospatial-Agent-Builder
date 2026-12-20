import os
root=os.environ.get('AGENT_DATA_DIR'); print('DATA',root)
for dirpath,dirs,files in os.walk(root):
 for f in files:
  p=os.path.join(dirpath,f); print(os.path.relpath(p,root), os.path.getsize(p))