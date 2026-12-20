from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('center=valid[1:-1,1:-1]\n','center=valid[1:-1,1:-1].copy()\n')
p.write_text(s)
