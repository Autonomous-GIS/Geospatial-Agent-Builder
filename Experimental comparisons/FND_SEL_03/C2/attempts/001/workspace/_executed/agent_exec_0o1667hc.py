import os, pathlib
base=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print(base)
for p in base.iterdir(): print(p.name, 'DIR' if p.is_dir() else p.stat().st_size)
