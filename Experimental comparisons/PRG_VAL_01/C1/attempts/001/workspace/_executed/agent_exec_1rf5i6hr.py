import os
root=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print(root, work)
for d in [root,work]:
 print('\n',d)
 for base,dirs,files in os.walk(d):
  print(base, files[:30]); dirs[:] = []