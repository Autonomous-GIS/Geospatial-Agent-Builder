import subprocess,os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); html=W/'corrected_local_explorer.html'; out=W/'explorer_preview.png'
cmd=['firefox','--headless','--window-size','1440,1000','--screenshot',str(out),html.as_uri()]
r=subprocess.run(cmd,capture_output=True,text=True,timeout=45)
print('return',r.returncode,'screenshot',out.exists(),out.stat().st_size if out.exists() else None)
print('stderr',r.stderr[-1500:]); print('stdout',r.stdout[-1000:])