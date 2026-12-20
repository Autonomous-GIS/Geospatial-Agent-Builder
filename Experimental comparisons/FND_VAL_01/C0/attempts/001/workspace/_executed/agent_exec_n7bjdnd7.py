import os
base=os.environ['AGENT_DATA_DIR']
print(base)
for root,dirs,files in os.walk(base):
 for f in files:
  p=os.path.join(root,f)
  print(os.path.relpath(p,base), os.path.getsize(p))