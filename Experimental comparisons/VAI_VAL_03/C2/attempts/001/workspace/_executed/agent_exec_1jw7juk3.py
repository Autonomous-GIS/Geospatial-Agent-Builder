import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'
s=p.read_text().replace('finite nonnegative distances for every King tract;', 'finite nonnegative distances for every included King tract;')
p.write_text(s)
