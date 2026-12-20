import os
root=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print('DATA',root,'WORK',work)
for d,_,fs in os.walk(root):
 for f in fs: print(os.path.join(d,f))