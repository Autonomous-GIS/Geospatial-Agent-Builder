import os
root=os.environ.get('AGENT_DATA_DIR')
print(root)
for d in [root, os.environ.get('AGENT_WORKSPACE')]:
 print('\n',d)
 for cur,dirs,files in os.walk(d):
  print(cur, files[:20]);
  if cur.count(os.sep)-d.count(os.sep)>2: dirs[:] = []