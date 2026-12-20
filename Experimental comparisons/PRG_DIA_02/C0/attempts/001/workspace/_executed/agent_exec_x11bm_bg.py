import os
for base in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\n',base)
 for root,dirs,files in os.walk(base):
  if root.count(os.sep)-base.count(os.sep)>2: dirs[:]=[]
  for f in files: print(os.path.join(root,f), os.path.getsize(os.path.join(root,f)))