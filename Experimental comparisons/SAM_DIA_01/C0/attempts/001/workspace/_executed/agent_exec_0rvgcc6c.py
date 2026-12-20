import os
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',base); print('WORK',ws)
for root,dirs,files in os.walk(base):
 for f in files:
  p=os.path.join(root,f); print(os.path.relpath(p,base),os.path.getsize(p))