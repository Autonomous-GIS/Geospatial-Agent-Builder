import os, json
print('workspace', os.environ.get('AGENT_WORKSPACE'))
print('data', os.environ.get('AGENT_DATA_DIR'))
for root in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\n',root)
 for d,ds,fs in os.walk(root):
  for f in fs[:]: print(os.path.relpath(os.path.join(d,f),root))
