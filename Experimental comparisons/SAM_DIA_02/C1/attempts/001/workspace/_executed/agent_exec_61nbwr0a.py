import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print(root, ws)
for dp,ds,fs in os.walk(root):
 for f in fs: print(os.path.join(dp,f), os.path.getsize(os.path.join(dp,f)))