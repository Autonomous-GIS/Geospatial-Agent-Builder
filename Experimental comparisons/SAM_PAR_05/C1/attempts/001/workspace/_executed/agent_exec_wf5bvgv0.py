import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',root,'WORK',ws)
for dp,ds,fs in os.walk(root):
 for f in fs: print(os.path.relpath(os.path.join(dp,f),root), os.path.getsize(os.path.join(dp,f)))