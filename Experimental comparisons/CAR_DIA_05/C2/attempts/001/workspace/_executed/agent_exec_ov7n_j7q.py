import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'analysis.py'; s=f.read_text(); old="roads['_wkb'] = roads.geometry.to_wkb()"; new="roads['_wkb'] = roads.geometry.normalize().to_wkb()"; assert old in s; f.write_text(s.replace(old,new))
import subprocess
r=subprocess.run(['python',str(f)],capture_output=True,text=True,timeout=180);print(r.returncode,r.stdout,r.stderr[-1000:])
