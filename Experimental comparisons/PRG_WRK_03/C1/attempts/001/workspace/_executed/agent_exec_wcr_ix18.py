import os
root=os.environ['AGENT_DATA_DIR']
for d,dirs,files in os.walk(root):
    print(d, files[:10], '... total',len(files))