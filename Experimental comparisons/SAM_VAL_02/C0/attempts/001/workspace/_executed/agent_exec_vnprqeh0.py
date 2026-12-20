from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'interpretation.md'
s=p.read_text()
s=s.replace('median absolute change is effectively **0 km** (4 m)', 'median absolute change is effectively **0 km** (about 4 mm)')
p.write_text(s)
print('updated', '4 mm' in p.read_text())