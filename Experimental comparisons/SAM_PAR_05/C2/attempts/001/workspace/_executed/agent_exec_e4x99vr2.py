import os
root=os.environ['AGENT_DATA_DIR']; print(root)
for d,_,fs in os.walk(root):
 for f in fs: print(os.path.relpath(os.path.join(d,f),root), os.path.getsize(os.path.join(d,f)))