import os
base=os.environ['AGENT_DATA_DIR']; print(base); print([(f, os.path.getsize(os.path.join(base,f))) for f in os.listdir(base)])