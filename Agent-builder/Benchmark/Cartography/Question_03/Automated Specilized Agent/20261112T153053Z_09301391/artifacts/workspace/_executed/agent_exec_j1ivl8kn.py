import os, glob
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(k, os.environ.get(k))
for folder in [os.environ.get('AGENT_WORKSPACE'),os.environ.get('AGENT_DATA_DIR')]:
 print('\n',folder)
 if folder and os.path.isdir(folder):
  for p in glob.glob(folder+'/**/*',recursive=True)[:80]: print(p)