import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'results.csv'
print('\n'.join(p.read_text().splitlines()[:4]))
