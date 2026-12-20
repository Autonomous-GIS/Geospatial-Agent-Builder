import os, glob
print('data',os.environ.get('AGENT_DATA_DIR')); print('workspace',os.environ.get('AGENT_WORKSPACE'))
for p in glob.glob(os.environ['AGENT_DATA_DIR']+'/**/*',recursive=True):
 if os.path.isfile(p): print(os.path.relpath(p,os.environ['AGENT_DATA_DIR']),os.path.getsize(p))