import os, pathlib
root=os.environ.get('AGENT_DATA_DIR')
print('data',root)
for p in pathlib.Path(root).rglob('*'):
 if p.is_file(): print(p.relative_to(root), p.stat().st_size)
