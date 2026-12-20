import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
for n in ('compare_developed_area.py','miami_developed_area_checks.csv','test_developed_area.py'):
 p=ws/n
 print(n,p.exists(),p.stat().st_size)
