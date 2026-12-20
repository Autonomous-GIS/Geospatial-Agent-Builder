from pathlib import Path
import os, subprocess,sys
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'
s=p.read_text().replace('{overlap} of the two top-three counties overlap','{overlap} of 3 counties in each top-three set overlap')
p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
print((W/'decision_note.md').read_text().splitlines()[2])