import os,glob
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
print(D,W)
for p in glob.glob(D+'/**/*',recursive=True):
 if os.path.isfile(p): print(os.path.relpath(p,D),os.path.getsize(p))