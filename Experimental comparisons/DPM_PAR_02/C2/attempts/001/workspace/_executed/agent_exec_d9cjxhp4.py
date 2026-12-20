import os, pathlib, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print('data',root,'workspace',ws)
for p in root.rglob('*'):
 if p.is_file(): print(p.relative_to(root),p.stat().st_size)
