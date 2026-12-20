import os
root=os.environ['AGENT_DATA_DIR']; print(root)
for d,dirs,fs in os.walk(root):
 for f in fs: print(os.path.join(d,f), os.path.getsize(os.path.join(d,f)))