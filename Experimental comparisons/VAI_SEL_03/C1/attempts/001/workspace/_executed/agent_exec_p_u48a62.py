import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print(root, ws)
for d in [root, ws]:
 print('\n',d)
 for dirpath, dirs, files in os.walk(d):
  level=dirpath.replace(d,'').count(os.sep)
  if level>2: dirs[:] = []
  print('  '*level+os.path.basename(dirpath)+'/')
  for f in files: print('  '*(level+1)+f)
