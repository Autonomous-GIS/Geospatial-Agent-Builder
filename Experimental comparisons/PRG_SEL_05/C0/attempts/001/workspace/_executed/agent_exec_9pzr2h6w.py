import os, pathlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); print(root); print([(p.name, p.stat().st_size) for p in root.iterdir()])