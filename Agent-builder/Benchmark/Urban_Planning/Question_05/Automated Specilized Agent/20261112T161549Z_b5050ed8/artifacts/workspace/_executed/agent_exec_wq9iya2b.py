import os
for root,dirs,files in os.walk(os.environ.get('AGENT_DATA_DIR','')):
    for f in files:
        print(os.path.join(root,f))