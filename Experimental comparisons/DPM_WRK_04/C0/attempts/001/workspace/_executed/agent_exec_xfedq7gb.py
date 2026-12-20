import os
root=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print('DATA',root,'WORK',ws)
for base,dirs,files in os.walk(root):
 for f in files: print(os.path.join(base,f),os.path.getsize(os.path.join(base,f)))