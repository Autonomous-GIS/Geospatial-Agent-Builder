import os,subprocess
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,'wordcount',len((ws/'decision_note.md').read_text().split()))
