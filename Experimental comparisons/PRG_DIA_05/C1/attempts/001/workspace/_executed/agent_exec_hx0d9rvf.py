import os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print(p)
for x in p.iterdir(): print(x.name, x.stat().st_size if x.is_file() else 'DIR')