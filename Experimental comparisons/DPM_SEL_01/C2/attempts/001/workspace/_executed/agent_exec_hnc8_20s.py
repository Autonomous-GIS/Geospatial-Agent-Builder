import os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('INPUT',p)
for x in p.iterdir(): print(x.name, x.stat().st_size, 'dir' if x.is_dir() else '')