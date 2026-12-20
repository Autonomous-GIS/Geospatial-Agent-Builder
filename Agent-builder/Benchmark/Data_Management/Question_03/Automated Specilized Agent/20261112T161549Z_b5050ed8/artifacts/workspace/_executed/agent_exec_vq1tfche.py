import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text().replace("engine='fiona'","engine='pyogrio'")
p.write_text(s)
print('pyogrio count',s.count("engine='pyogrio'"))
