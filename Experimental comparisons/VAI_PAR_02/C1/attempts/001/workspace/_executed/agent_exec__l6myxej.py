import os
root=os.environ.get('AGENT_DATA_DIR'); print(root)
for base,dirs,files in os.walk(root):
 print(base, files[:20]);
 if base.count(os.sep)-root.count(os.sep)>2: dirs[:] = []