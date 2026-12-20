import os
print('DATA',os.environ.get('AGENT_DATA_DIR')); print('WORK',os.environ.get('AGENT_WORKSPACE'))
for base in [os.environ.get('AGENT_DATA_DIR'),os.environ.get('AGENT_WORKSPACE')]:
 print('\n',base)
 for root,dirs,files in os.walk(base):
  print(root, files[:25]);
  if root.count(os.sep)-base.count(os.sep)>2: dirs[:]=[]