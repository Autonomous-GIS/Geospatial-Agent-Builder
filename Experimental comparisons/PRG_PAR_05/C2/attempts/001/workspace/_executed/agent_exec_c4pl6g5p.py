import os, subprocess,sys
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'test_analysis.py'
s=p.read_text().replace('box(4, 14, 16, 26)', 'box(4, 4, 21, 26)').replace('# Four pixel centers fall in the zone; its edges also touch surrounding cells.', '# Center samples cover five valid cells; the east edge also touches a third column.')
s=s.replace('assert row.center_valid_cells == 3','assert row.center_valid_cells == 5').replace('assert row.center_developed_cells == 1','assert row.center_developed_cells == 3').replace('abs(row.center_share - 1 / 3)', 'abs(row.center_share - 3 / 5)')
p.write_text(s)
ws=p.parent
r=subprocess.run([sys.executable,'-m','pytest','-q',str(ws/'test_analysis.py')],cwd=ws,text=True,capture_output=True)
print(r.returncode,r.stdout[-1200:],r.stderr[:500])