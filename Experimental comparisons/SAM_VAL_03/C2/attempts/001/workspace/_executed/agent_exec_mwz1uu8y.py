import os, pathlib
for p in [os.environ.get('AGENT_DATA_DIR'),os.environ.get('AGENT_WORKSPACE')]: print(p)
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for x in root.rglob('*'):
 if x.is_file(): print(x.relative_to(root), x.stat().st_size)
