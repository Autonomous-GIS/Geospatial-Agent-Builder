import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print(root,ws)
for d,dirs,files in os.walk(root):
 print(d, files[:30]);
 if d.count(os.sep)-root.count(os.sep)>3: dirs[:]=[]