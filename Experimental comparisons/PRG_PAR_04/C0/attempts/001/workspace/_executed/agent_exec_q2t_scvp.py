import os
root=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print(root,work)
for base,dirs,files in os.walk(root):
 for f in files: print(os.path.join(base,f), os.path.getsize(os.path.join(base,f)))