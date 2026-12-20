import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print('DATA',root,'WS',ws)
for d in [root,ws]:
 print('\n',d)
 for x in os.listdir(d or '.')[:100]: print(x)
