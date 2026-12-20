from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace('paired.developed_share_valid_mapped_pct)', 'paired.developed_share_valid_land_pct)'); p.write_text(s)
