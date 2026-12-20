import os, pathlib, subprocess, pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run(['python','analysis.py'],cwd=w,capture_output=True,text=True)
print('cli',p.returncode,p.stdout.strip(),p.stderr.strip())
df=pd.read_csv(w/'results.csv',dtype={'GEOID':str})
print('csv',df.shape,'unique IDs',df.GEOID.nunique(),'missing',df.isna().sum().sum())
print('files',[(n,(w/n).stat().st_size) for n in ['results.csv','decision_note.md','analysis.py','test_analysis.py']])
