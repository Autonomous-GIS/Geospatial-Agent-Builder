import os, subprocess, sys, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
p=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_analysis.py')],capture_output=True,text=True); print('pytest:',p.returncode,p.stdout,p.stderr)
