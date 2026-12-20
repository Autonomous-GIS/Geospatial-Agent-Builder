import os
base=os.environ.get('AGENT_DATA_DIR'); print(base); print(os.listdir(base)[:30]); print('workspace',os.environ.get('AGENT_WORKSPACE'))