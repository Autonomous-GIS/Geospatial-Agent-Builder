from pathlib import Path
import os,json,re,subprocess
W=Path(os.environ['AGENT_WORKSPACE']);p=W/'_harness_tmp.js';s=p.read_text();s=s.replace("const console={error(...x){throw Error(x.join(' '))}};", "const console={error(...x){print('APPERROR '+x.map(y=>y&&y.message||String(y)).join(' '))}};")
s=s.replace("if(app.parks.length!==2061", "print('LOADED '+app.parks.length+' '+app.schools.length+' '+app.ntas.length+' err='+document.getElementById('loadError').textContent);if(app.parks.length!==2061")
p.write_text(s);r=subprocess.run(['/usr/bin/gjs',str(p),str(W)],capture_output=True,text=True,timeout=60)
print('exit',r.returncode,'out',r.stdout[-1600:],'err',r.stderr[-800:])