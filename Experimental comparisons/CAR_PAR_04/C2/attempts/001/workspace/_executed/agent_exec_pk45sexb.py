import os, pathlib
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print('DATA',root); print('WS',ws)
for p in pathlib.Path(root).rglob('*'):
 if p.is_file(): print(p.relative_to(root), p.stat().st_size)
