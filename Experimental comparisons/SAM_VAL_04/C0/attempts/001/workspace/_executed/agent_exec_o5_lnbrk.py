import os
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
print(D,W)
for root,dirs,files in os.walk(D):
 for f in files: print(os.path.join(root,f), os.path.getsize(os.path.join(root,f)))