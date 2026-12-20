import os,shutil
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for n in ['brooklyn_older_draft_a.png','brooklyn_older_draft_b.png']:
 shutil.copy2(D/n,W/n)
print('copied')