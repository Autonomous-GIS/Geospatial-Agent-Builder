import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text();s=s.replace('    primary_key = keys[0] if len(keys) == 1 else pd.NA\n','');p.write_text(s)
