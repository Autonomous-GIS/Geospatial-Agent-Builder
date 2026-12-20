import os, pathlib
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
print('DATA',D,'WORK',W)
for p in pathlib.Path(D).rglob('*'):
 if p.is_file(): print(p.relative_to(D),p.stat().st_size)
