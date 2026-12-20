import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print(root, ws)
for base in [root,ws]:
 print('\n',base)
 for d,_,fs in os.walk(base):
  for f in fs[:]: print(os.path.join(d,f), os.path.getsize(os.path.join(d,f)))
