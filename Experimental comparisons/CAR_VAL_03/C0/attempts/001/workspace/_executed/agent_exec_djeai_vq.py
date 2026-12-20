import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:2000])
if r.returncode==0:
 import pandas as pd
 d=pd.read_csv(os.path.join(ws,'map_data.csv')); print(d.to_string(index=False)); print([(f,os.path.getsize(os.path.join(ws,f))) for f in ['map.png','map_data.csv','analysis.py']])