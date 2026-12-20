import os, pathlib
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print('DATA',D)
for p in D.rglob('*'):
 if p.is_file(): print(p.relative_to(D),p.stat().st_size)
print('workspace',W)