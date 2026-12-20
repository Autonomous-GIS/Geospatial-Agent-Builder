import os
p=os.environ['AGENT_DATA_DIR']
print(p)
for root,dirs,files in os.walk(p):
 print(root, files[:20])