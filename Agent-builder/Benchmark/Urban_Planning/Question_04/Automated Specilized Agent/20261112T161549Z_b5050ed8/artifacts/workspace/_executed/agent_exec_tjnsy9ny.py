import os
print('WORKSPACE',os.environ.get('AGENT_WORKSPACE'))
print('DATA',os.environ.get('AGENT_DATA_DIR'))
for p in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\n',p)
 for root,dirs,files in os.walk(p):
  if root.count(os.sep)-p.count(os.sep)>2: dirs[:]=[]
  for f in files: print(os.path.join(root,f))