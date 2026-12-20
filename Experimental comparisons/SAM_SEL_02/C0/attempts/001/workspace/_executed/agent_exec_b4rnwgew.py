import os
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',base); print('WORK',ws)
for root,dirs,files in os.walk(base):
 for f in files: print(os.path.join(root,f),os.path.getsize(os.path.join(root,f)))