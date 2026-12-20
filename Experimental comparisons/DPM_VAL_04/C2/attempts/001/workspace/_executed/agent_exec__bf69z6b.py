import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'results.csv'
print(p.read_text().splitlines()[0]);print(p.read_text().splitlines()[1]);print(p.read_text().splitlines()[-1])