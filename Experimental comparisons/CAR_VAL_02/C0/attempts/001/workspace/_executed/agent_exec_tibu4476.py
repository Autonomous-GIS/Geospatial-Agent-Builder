import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print('data',root,'workspace',ws)
for d in [root,ws]:
 print('\n',d)
 for f in os.listdir(d): print(f)