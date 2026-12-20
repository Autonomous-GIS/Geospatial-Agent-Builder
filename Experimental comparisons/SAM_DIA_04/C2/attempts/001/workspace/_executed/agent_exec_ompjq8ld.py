from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text(); s=s.replace('unweighted = float(tract_pct.mean())','unweighted = float(tract_pct.mean())\n    print("tract ratios", sorted(zip(tract_pct.round(4), v.round(2)))[:5], sorted(zip(tract_pct.round(4), v.round(2)))[-5:])')
p.write_text(s)
