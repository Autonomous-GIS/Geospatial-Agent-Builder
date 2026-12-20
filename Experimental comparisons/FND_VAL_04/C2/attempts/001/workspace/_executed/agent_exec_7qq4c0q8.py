from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'validation.md'
for line in p.read_text().splitlines():
 if 'Sum of CSV' in line: print(line)
