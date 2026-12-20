import os
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
print(root, ws)
for d,dirs,files in os.walk(root):
    print(d, files[:30])