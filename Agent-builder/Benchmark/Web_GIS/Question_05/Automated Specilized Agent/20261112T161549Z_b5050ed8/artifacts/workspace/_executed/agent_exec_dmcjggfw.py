from pathlib import Path
import os,subprocess
W=Path(os.environ['AGENT_WORKSPACE']);p=W/'_harness_tmp.js';s=p.read_text().replace("printerr(e.stack||String(e))", "printerr('ERROR '+String(e)+' STACK '+String(e.stack))");p.write_text(s);r=subprocess.run(['/usr/bin/gjs',str(p),str(W)],capture_output=True,text=True,timeout=120);print(r.stdout[-2000:])