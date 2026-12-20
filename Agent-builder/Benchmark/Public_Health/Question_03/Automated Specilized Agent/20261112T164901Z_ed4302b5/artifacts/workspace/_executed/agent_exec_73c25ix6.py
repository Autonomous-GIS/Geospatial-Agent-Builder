import os, glob
print('DATA',os.environ.get('AGENT_DATA_DIR'))
for f in glob.glob(os.environ.get('AGENT_DATA_DIR','')+'/**/*',recursive=True):
 if os.path.isfile(f): print(f)
