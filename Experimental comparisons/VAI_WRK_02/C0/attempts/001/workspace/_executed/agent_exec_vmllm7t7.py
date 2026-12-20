import os
base=os.environ['AGENT_DATA_DIR']
print(base)
for root,dirs,files in os.walk(base):
 print(root, files[:10])
 if root.count(os.sep)-base.count(os.sep)>2: dirs[:] = []