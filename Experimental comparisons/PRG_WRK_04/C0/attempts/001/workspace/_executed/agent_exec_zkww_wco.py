import os
from pathlib import Path
for root,dirs,files in os.walk(os.environ['AGENT_DATA_DIR']):
    print(root, files[:30])