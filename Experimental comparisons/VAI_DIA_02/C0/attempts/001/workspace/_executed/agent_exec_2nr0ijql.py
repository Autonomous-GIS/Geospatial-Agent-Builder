import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'pa_pm25_review.csv'
print(p.read_text().splitlines()[0]); print(p.read_text().splitlines()[1]); print('size',p.stat().st_size)