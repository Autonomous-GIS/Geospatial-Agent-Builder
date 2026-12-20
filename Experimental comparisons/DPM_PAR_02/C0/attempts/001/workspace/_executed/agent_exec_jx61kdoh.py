import os
root=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print(root,work)
for d,ds,fs in os.walk(root):
 for f in fs: print(os.path.join(d,f), os.path.getsize(os.path.join(d,f)))