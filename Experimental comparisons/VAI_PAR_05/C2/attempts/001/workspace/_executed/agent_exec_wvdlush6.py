import os,subprocess
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True)
print('rc',p.returncode);print(p.stdout);print(p.stderr)
