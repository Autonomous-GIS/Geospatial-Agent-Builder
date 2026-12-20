import os
print('DATA',os.environ.get('AGENT_DATA_DIR'))
print('WORK',os.environ.get('AGENT_WORKSPACE'))
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
    print(root, files[:30])
    if root.count(os.sep)-os.environ['AGENT_DATA_DIR'].count(os.sep)>2: dirs[:] = []