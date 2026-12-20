import os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('data',p)
for f in p.rglob('*'):
 if f.is_file(): print(f.relative_to(p), f.stat().st_size)
