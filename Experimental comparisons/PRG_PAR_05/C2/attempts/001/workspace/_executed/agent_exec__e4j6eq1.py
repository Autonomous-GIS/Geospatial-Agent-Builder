import os, subprocess,sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,'-m','pytest','-x','-q',str(ws/'test_analysis.py')],cwd=ws,text=True,capture_output=True)
print(r.stdout[:1800])