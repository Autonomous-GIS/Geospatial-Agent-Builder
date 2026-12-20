import os
print('DATA',os.environ.get('AGENT_DATA_DIR')); print('WORK',os.environ.get('AGENT_WORKSPACE'))
for root,ds,fs in os.walk(os.environ['AGENT_DATA_DIR']):
 for f in fs: print(os.path.relpath(os.path.join(root,f),os.environ['AGENT_DATA_DIR']), os.path.getsize(os.path.join(root,f)))