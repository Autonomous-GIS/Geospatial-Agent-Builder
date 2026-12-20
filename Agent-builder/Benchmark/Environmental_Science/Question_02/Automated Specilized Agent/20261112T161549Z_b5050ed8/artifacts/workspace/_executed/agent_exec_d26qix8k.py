import os, glob
print('workspace',os.environ.get('AGENT_WORKSPACE'))
print('data',os.environ.get('AGENT_DATA_DIR'))
print('files:')
for p in glob.glob(os.environ['AGENT_DATA_DIR']+'/**/*',recursive=True):
 if os.path.isfile(p): print(p, os.path.getsize(p))