import os, glob
for d in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\nDIR',d)
 for f in glob.glob(d+'/**/*',recursive=True)[:100]:
  print(os.path.relpath(f,d))