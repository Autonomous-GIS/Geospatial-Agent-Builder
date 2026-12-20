import os
print('data',os.listdir(os.environ['AGENT_DATA_DIR']))
print('workspace',os.listdir(os.environ['AGENT_WORKSPACE']))