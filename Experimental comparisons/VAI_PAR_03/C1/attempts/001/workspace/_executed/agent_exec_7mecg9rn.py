import os
root=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print('data',root,'work',work)
for d in [root,work]:
 print('\n',d)
 for r,ds,fs in os.walk(d):
  level=r.replace(d,'').count(os.sep)
  if level>3: ds[:]=[]; continue
  print(r,fs[:25])