from pathlib import Path
import os,subprocess
W=Path(os.environ['AGENT_WORKSPACE']);p=W/'_harness_tmp.js';s=p.read_text().replace("const zeroNta=app.ntas.find(n=>n.properties.nta2020==='BK0261');app.selectedNta='BK0261';", "const zeroNta=app.ntas.find(n=>n.properties.nta2020==='BK0771');app.selectedNta='BK0771';")
p.write_text(s);r=subprocess.run(['/usr/bin/gjs',str(p),str(W)],capture_output=True,text=True,timeout=120);print('return',r.returncode,'out',r.stdout[-1200:],'err',r.stderr[-600:])