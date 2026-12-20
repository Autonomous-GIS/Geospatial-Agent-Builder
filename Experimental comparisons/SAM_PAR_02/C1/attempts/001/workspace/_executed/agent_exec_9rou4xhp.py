import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print(root, ws)
for d,dirs,files in os.walk(root):
 for f in files: print(os.path.join(d,f), os.path.getsize(os.path.join(d,f)))