import os
print('DATA',os.environ.get('AGENT_DATA_DIR')); print('WORK',os.environ.get('AGENT_WORKSPACE'))
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
 for f in files:
  print(os.path.relpath(os.path.join(root,f), os.environ['AGENT_DATA_DIR']))