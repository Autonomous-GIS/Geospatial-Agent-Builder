import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',root,'WS',ws)
for base,dirs,files in os.walk(root):
 for f in files:
  p=os.path.join(base,f)
  print(os.path.relpath(p,root),os.path.getsize(p))