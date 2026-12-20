import os
for d in [os.environ.get('AGENT_DATA_DIR'),os.environ.get('AGENT_WORKSPACE')]:
 print(d, os.listdir(d)[:30] if d and os.path.isdir(d) else None)