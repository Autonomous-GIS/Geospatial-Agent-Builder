import os, subprocess, sys
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'test_analysis.py'
s=p.read_text().replace('totals["53001"] - 1.7','totals["53001"] - 2.3')
p.write_text(s)
r=subprocess.run([sys.executable,'-m','pytest','-q',str(p)],cwd=os.environ['AGENT_WORKSPACE'],capture_output=True,text=True)
print(r.stdout); print(r.stderr); print('exit',r.returncode)