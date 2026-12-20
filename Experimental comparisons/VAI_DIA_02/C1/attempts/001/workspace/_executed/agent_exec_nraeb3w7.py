import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',root); print('WORK',ws)
for d in [root, ws]:
 print('\n',d)
 for dirpath,dirs,files in os.walk(d):
  depth=dirpath[len(d):].count(os.sep)
  if depth>2: dirs[:]=[]; continue
  for f in files: print(os.path.join(dirpath,f))