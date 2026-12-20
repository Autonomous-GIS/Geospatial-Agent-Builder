import os
base=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE'); print(base, ws)
for root,dirs,files in os.walk(base):
 print(root, files[:20]);
 if root.count(os.sep)-base.count(os.sep)>2: dirs[:] = []