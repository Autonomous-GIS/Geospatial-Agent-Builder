import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,'-m','unittest','-v','test_terrain_cover_pipeline.py'],cwd=ws,text=True,capture_output=True)
print('TEST',r.returncode,r.stdout,r.stderr)
r2=subprocess.run([sys.executable,str(ws/'terrain_cover_pipeline.py'),'--data-dir',os.environ['AGENT_DATA_DIR'],'--output-dir',str(ws)],cwd=ws,text=True,capture_output=True,timeout=300)
print('PIPELINE',r2.returncode,r2.stdout,r2.stderr[-4000:])