import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('int((mask_centre & ~positive).sum()),\n    "Full tagged record length minus its within-polygon clipped part."', 'int((mask_centre & ((whole_candidate_m - clip_m) > 0.001)).sum()),\n    "Full tagged record length minus its within-polygon clipped part."')
p.write_text(s)
print('corrected outside-portion record count')