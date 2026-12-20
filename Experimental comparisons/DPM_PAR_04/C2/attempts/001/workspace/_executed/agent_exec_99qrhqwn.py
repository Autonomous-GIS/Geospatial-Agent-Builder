import os,subprocess,sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',p.returncode); print(p.stdout); print(p.stderr)
assert p.returncode==0
print('note_words',len((ws/'decision_note.md').read_text().split()))
