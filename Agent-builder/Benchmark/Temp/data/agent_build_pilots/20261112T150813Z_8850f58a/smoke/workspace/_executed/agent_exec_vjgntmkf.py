import os, json
print('workspace',os.environ.get('AGENT_WORKSPACE'))
print('data',os.environ.get('AGENT_DATA_DIR'))
for base in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
    print('\n',base)
    if base and os.path.isdir(base):
        print(os.listdir(base))