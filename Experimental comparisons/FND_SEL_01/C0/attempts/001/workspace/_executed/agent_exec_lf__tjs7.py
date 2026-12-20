import os
for base in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print(base)
 for root,dirs,files in os.walk(base):
  print(root, files[:30]); dirs[:] = []