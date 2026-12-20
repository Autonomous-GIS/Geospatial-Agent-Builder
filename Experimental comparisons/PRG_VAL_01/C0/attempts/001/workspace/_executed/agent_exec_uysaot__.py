import os
root=os.environ.get('AGENT_DATA_DIR'); work=os.environ.get('AGENT_WORKSPACE')
print('DATA',root,'WORK',work)
for base,dirs,files in os.walk(root):
    rel=os.path.relpath(base,root)
    if rel.count(os.sep)>3: dirs[:]=[]
    print(rel, files[:30])