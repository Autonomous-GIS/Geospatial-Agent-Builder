import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'miami_developed_area_checks.csv'
print(p.read_text())