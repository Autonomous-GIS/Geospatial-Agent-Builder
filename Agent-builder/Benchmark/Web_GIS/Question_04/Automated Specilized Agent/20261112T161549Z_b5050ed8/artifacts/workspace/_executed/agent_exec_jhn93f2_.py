import os,subprocess
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); html=(W/'brooklyn_school_explorer.html').resolve().as_uri(); out=W/'explorer_smoke.png'
p=subprocess.run(['firefox','--headless','--screenshot',str(out),'--window-size','1440,1100',html],capture_output=True,text=True,timeout=45)
print('exit',p.returncode,'screenshot',out.exists(),out.stat().st_size if out.exists() else 0)
print('stderr',p.stderr[-1000:])
