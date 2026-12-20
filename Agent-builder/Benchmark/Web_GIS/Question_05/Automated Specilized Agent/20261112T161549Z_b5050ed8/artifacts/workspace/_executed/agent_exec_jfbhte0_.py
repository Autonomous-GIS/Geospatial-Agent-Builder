from pathlib import Path
import os,subprocess
W=Path(os.environ['AGENT_WORKSPACE']);p=W/'_harness_tmp.js';s=p.read_text().replace("print('APPERROR '+x.map(y=>y&&y.message||String(y)).join(' '))", "print('APPERROR '+(x[0]&&x[0].stack||x.map(String).join(' ')))")
p.write_text(s);r=subprocess.run(['/usr/bin/gjs',str(p),str(W)],capture_output=True,text=True,timeout=60)
print(r.stdout[-2400:])