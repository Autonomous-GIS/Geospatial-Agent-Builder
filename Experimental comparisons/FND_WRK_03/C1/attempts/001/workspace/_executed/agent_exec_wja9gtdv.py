import os
root=os.environ['AGENT_DATA_DIR']; print(root); print([(f,os.path.getsize(os.path.join(root,f))) for f in os.listdir(root)])