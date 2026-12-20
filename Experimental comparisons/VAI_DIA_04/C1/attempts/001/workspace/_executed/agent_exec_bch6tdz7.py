import os
base=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print(base,work)
for root,dirs,files in os.walk(base):
 for f in files: print(os.path.join(root,f),os.path.getsize(os.path.join(root,f)))