import os
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',base,'\nWORK',ws)
for root,ds,fs in os.walk(base):
 for f in fs: print(os.path.join(root,f), os.path.getsize(os.path.join(root,f)))