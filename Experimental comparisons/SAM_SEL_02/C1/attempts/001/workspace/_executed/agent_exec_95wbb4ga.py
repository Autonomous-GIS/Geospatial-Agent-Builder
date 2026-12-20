import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',root); print('WS',ws)
for d,dirs,files in os.walk(root):
 print(d, files[:20])
 if d.count(os.sep)-root.count(os.sep)>2: dirs[:] = []