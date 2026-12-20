import os, json
print('workspace',os.environ.get('AGENT_WORKSPACE'))
print('data',os.environ.get('AGENT_DATA_DIR'))
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
    for f in files:
        p=os.path.join(root,f)
        print(os.path.relpath(p,os.environ['AGENT_DATA_DIR']), os.path.getsize(p))