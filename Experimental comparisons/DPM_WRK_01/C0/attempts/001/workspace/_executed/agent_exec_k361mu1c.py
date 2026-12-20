import os
for root,ds,fs in os.walk(os.environ['AGENT_DATA_DIR']):
 print(root, fs[:30])