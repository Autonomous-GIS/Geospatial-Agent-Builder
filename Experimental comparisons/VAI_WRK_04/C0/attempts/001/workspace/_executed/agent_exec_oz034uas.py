import os
for base in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print(base, os.listdir(base) if base and os.path.isdir(base) else None)
