import os
print(os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE'))
for d in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\n',d)
 for root,dirs,files in os.walk(d):
  print(root, files[:20]);
  if root.count(os.sep)-d.count(os.sep)>2: dirs[:] = []