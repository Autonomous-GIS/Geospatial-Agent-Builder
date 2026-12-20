import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(ws/'analysis.py'),'--tracts',str(data/'tracts_wa.gpkg'),'--roads',str(data/'roads_wa.gpkg'),'--output',str(ws/'results.csv')],capture_output=True,text=True,timeout=300)
print('analysis rc',r.returncode,'stdout',r.stdout[-1500:],'stderr',r.stderr[-3000:])
t=subprocess.run([sys.executable,'-m','unittest','-v','test_analysis.py'],cwd=ws,capture_output=True,text=True,timeout=120)
print('tests rc',t.returncode,'stdout',t.stdout,'stderr',t.stderr)
