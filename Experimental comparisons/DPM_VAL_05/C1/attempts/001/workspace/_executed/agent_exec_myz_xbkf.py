from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('out_cols = [c for c in tracts.columns if c != "geometry"] + value_cols + [', 'out_cols = [(c + "_geo" if c in acs_harris.columns and c != "GEOID" else c) for c in tracts.columns if c != "geometry"] + value_cols + [')
p.write_text(s)
print('updated')