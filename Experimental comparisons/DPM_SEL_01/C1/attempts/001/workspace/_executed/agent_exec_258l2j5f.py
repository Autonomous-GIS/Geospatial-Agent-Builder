import os
root=os.environ['AGENT_DATA_DIR']
print(root)
for dp,ds,fs in os.walk(root):
 for f in fs:
  p=os.path.join(dp,f)
  print(os.path.relpath(p,root), os.path.getsize(p))