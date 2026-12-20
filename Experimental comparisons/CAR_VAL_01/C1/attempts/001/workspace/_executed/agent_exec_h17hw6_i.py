import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print(root,ws)
for d in [root,ws]:
 print('\n',d)
 for x in os.listdir(d): print(x, os.path.getsize(os.path.join(d,x)))