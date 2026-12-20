import os, glob
print('workspace', os.environ.get('AGENT_WORKSPACE'))
print('data', os.environ.get('AGENT_DATA_DIR'))
for root in [os.environ.get('AGENT_WORKSPACE'),os.environ.get('AGENT_DATA_DIR')]:
 print('\n',root)
 for f in glob.glob(root+'/**/*',recursive=True):
  if os.path.isfile(f): print(os.path.relpath(f,root), os.path.getsize(f))