import os
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
 print(root, files[:20])
 if root.count(os.sep)-os.environ['AGENT_DATA_DIR'].count(os.sep)>2: dirs[:] = []