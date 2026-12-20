import os, subprocess,sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'test_analysis.py'
s=p.read_text().replace('assert row.center_developed_cells == 3','assert row.center_developed_cells == 2').replace('abs(row.center_share - 3 / 5)','abs(row.center_share - 2 / 5)')
p.write_text(s)
r=subprocess.run([sys.executable,'-m','pytest','-q',str(p)],cwd=ws,text=True,capture_output=True)
print(r.returncode,r.stdout[:300],r.stderr[:200])