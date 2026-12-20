import os
for root,var in [(os.environ.get('AGENT_DATA_DIR'), 'DATA'),(os.environ.get('AGENT_WORKSPACE'),'WORK')]:
 print(var, root)
 for d,_,fs in os.walk(root):
  for f in fs:
   print(os.path.relpath(os.path.join(d,f),root), os.path.getsize(os.path.join(d,f)))