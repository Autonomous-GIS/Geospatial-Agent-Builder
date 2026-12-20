import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'test_analysis.py'; s=p.read_text().replace('box(1.45,0.1,1.55,3.9)','box(1.2,0.1,1.3,3.9)'); p.write_text(s)
