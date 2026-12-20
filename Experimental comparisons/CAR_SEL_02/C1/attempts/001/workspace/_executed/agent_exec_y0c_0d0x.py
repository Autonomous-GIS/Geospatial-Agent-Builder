import os
root=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print('data',root,'work',work)
for d in [root,work]:
 print('\n',d)
 for base,dirs,files in os.walk(d):
  print(base, files[:20]);
  if base.count(os.sep)-d.count(os.sep)>=2: dirs[:] = []