import os
base=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print('DATA',base,'WORK',work)
for root,dirs,files in os.walk(base):
    print(root, files[:15])
    if root.count(os.sep)-base.count(os.sep)>2: dirs[:] = []