import os
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
 print(root, files[:15], 'dirs', dirs[:10])