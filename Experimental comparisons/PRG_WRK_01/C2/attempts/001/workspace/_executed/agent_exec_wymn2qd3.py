import os,sys,subprocess
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(ws/'poverty_pipeline.py'),'--csv',str(data/'acs_fl.csv'),'--boundaries',str(data/'counties.geojson'),'--out-dir',str(ws)],capture_output=True,text=True)
print('pipeline status',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-2000:])
t=subprocess.run([sys.executable,'-m','pytest','-q',str(ws/'test_poverty_pipeline.py')],capture_output=True,text=True,cwd=ws)
print('tests',t.returncode,t.stdout,t.stderr[-3000:])