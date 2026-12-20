import os
print('DATA',os.environ.get('AGENT_DATA_DIR'))
print('WORK',os.environ.get('AGENT_WORKSPACE'))
print(os.listdir(os.environ['AGENT_DATA_DIR']))