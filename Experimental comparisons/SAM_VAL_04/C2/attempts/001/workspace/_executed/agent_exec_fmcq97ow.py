from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'results.csv'
print(p.read_text().splitlines()[:3])