import os, pathlib
for env in ['AGENT_DATA_DIR','AGENT_WORKSPACE']:
 p=pathlib.Path(os.environ[env]); print(env,p, [(x.name, x.stat().st_size) for x in p.iterdir()])