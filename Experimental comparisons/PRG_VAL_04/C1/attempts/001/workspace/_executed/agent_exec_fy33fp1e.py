import os
root=os.environ['AGENT_DATA_DIR']
print(root)
for dp,ds,fs in os.walk(root):
 for f in fs:
  print(os.path.relpath(os.path.join(dp,f),root))