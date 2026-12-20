import os
for root,ds,fs in os.walk(os.environ['AGENT_DATA_DIR']):
 for f in fs: print(os.path.join(root,f), os.path.getsize(os.path.join(root,f)))