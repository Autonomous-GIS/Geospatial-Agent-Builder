import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(ws/'analysis.py'),'--data-dir',str(data),'--output-dir',str(ws)],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr)
if r.returncode==0:
 import pandas as pd
 q=pd.read_csv(ws/'results.csv'); print(q.to_string(index=False))