import os
base=os.environ.get('AGENT_DATA_DIR'); print('data',base); print(os.listdir(base)[:50] if base and os.path.isdir(base) else None)