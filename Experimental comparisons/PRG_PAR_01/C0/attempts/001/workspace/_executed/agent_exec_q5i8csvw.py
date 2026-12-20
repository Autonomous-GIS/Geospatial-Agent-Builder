import os, subprocess, sys, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
env=os.environ.copy(); env['PYTHONPATH']=str(ws)
a=subprocess.run([sys.executable,'-m','unittest','-v','test_nearest.py'],cwd=ws,env=env,text=True,capture_output=True)
print('TEST EXIT',a.returncode); print(a.stdout); print(a.stderr)
b=subprocess.run([sys.executable,str(ws/'nearest_hospital.py')],cwd=ws,env=env,text=True,capture_output=True)
print('MAIN EXIT',b.returncode); print(b.stdout,b.stderr)
if b.returncode==0:
 import pandas as pd
 out=pd.read_csv(ws/'king_nearest_hospital.csv')
 print('OUTPUT',out.shape, list(out.columns)); print(out.head(3).to_string(index=False)); print(out[['classification_within_5_miles','classification_within_10_miles']].apply(pd.Series.value_counts).fillna(0).to_string())
