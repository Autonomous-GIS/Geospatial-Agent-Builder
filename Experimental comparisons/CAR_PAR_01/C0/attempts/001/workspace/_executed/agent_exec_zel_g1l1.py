import os
root=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print(root, work)
for d in [root, work]:
 print('\n',d)
 for x in os.listdir(d)[:30]: print(x)