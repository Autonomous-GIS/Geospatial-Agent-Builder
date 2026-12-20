import os,glob
for d in [os.environ.get('AGENT_DATA_DIR'),os.environ.get('AGENT_WORKSPACE')]:
 print('\n',d)
 for p in glob.glob(d+'/**/*',recursive=True)[:100]:
  print(p, os.path.getsize(p) if os.path.isfile(p) else 'DIR')