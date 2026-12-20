import os
base=os.environ['AGENT_DATA_DIR']; print(base)
for root,dirs,files in os.walk(base):
 for f in files: print(os.path.relpath(os.path.join(root,f),base), os.path.getsize(os.path.join(root,f)))