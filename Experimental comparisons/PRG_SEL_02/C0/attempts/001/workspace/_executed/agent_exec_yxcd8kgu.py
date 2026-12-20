from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'validation.csv'
print(p.read_text().splitlines()[:3])