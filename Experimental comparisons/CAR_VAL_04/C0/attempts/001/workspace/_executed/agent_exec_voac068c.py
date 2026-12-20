import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print('DATA',root,'WS',ws)
for d,_,fs in os.walk(root):
 for f in fs: print(os.path.join(d,f), os.path.getsize(os.path.join(d,f)))