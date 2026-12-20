import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('origins = np.array([[0.0, 0.0], [20.0, 0.0]])\n    hospitals = np.array([[0.0, 0.0], [3.0, 4.0], [-3.0, 4.0], [6.0, 8.0]])','origins = np.array([[0.0, 0.0], [20_000.0, 0.0]])\n    hospitals = np.array([[0.0, 0.0], [3_000.0, 4_000.0], [-3_000.0, 4_000.0], [6_000.0, 8_000.0]])').replace('assert d[0, 0] == 0 and d[0, 1] == d[0, 2] == 5 and d[0, 3] == 10','assert d[0, 0] == 0 and d[0, 1] == d[0, 2] == 5_000 and d[0, 3] == 10_000')
p.write_text(s)
print('toy fixed', '5000' in s)