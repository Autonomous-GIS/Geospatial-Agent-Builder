import os
base=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print('DATA',base,'WORK',ws)
for root,dirs,files in os.walk(base):
    for f in files:
        p=os.path.join(root,f)
        print(os.path.relpath(p,base), os.path.getsize(p))