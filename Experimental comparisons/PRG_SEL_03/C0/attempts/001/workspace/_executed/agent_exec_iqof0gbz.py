import os
root=os.environ.get('AGENT_DATA_DIR'); print(root)
for d,dirs,files in os.walk(root):
 print(d,files[:10]);
 if d.count(os.sep)-root.count(os.sep)>2: dirs[:] = []