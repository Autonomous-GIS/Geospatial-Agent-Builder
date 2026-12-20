import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',root,'WORKSPACE',ws)
for d in [root,ws]:
 print('\n',d)
 for x in os.listdir(d): print(x)