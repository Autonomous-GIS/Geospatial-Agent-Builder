import os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print('DATA',p)
for x in p.rglob('*'):
 if x.is_file(): print(x.relative_to(p), x.stat().st_size)
print('WORK',w)
