import os, pathlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print('INPUT',root)
for p in root.rglob('*'):
 if p.is_file(): print(p.relative_to(root), p.stat().st_size)
print('workspace',ws)
