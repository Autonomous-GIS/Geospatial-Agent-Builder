import os
root=os.environ['AGENT_DATA_DIR']; print(root)
for dirpath,dirs,files in os.walk(root):
    print(dirpath, files[:30])