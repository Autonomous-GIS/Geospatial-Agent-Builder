from pathlib import Path
import os, runpy
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('fig.add_axes([0.04, 0.08, 0.68, 0.84])','fig.add_axes([0.04, 0.16, 0.69, 0.67])')
p.write_text(s)
runpy.run_path(str(p),run_name='__main__')