import os
print('data',os.environ.get('AGENT_DATA_DIR'))
print(os.listdir(os.environ['AGENT_DATA_DIR']))