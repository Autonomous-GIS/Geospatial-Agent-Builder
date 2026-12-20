import os,subprocess,sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr)
if r.returncode: raise RuntimeError('script failed')
import pandas as pd
x=pd.read_csv(w/'results.csv')
print('shape',x.shape,'columns',x.columns.tolist())
print(x.head(3).to_string(index=False))
