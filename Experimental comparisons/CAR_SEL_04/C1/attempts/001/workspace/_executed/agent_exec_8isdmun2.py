import os
base=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print('DATA',base,'WS',ws)
for root,dirs,files in os.walk(base):
 for f in files: print(os.path.join(root,f))