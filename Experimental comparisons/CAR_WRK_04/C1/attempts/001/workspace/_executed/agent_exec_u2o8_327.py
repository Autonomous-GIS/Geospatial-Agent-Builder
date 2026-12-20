import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read(); s=s.replace('loc="lower left", frameon=True','loc="upper left", frameon=True'); open(p,'w').write(s)
import subprocess,sys
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=120); print(r.returncode,r.stdout,r.stderr[:1000])