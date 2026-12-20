import os
base=os.environ.get('AGENT_DATA_DIR'); ws=os.environ.get('AGENT_WORKSPACE')
print('DATA',base,'WORKSPACE',ws)
for root,dirs,files in os.walk(base):
    print(root, files[:30])
