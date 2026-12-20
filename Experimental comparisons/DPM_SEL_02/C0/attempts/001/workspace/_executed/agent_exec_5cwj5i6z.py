import os
root=os.environ['AGENT_DATA_DIR']; print(root)
for dp,ds,fs in os.walk(root):
 for f in fs: print(os.path.join(dp,f), os.path.getsize(os.path.join(dp,f)))