import os
for d in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print(d)
 for root,dirs,files in os.walk(d):
  depth=root[len(d or ''):].count(os.sep)
  if depth>2: dirs[:]=[]; continue
  print(root, files[:20])