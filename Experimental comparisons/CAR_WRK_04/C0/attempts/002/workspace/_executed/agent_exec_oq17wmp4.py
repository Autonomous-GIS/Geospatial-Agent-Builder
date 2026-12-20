import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py';s=open(p).read();s=s.replace('Poverty figures are estimates and may have sampling uncertainty. Tract area coverage', 'Poverty figures are estimates and may have sampling uncertainty. One tract has a zero poverty-universe estimate, so its rate is undefined and it is shown as no data. Tract area coverage');open(p,'w').write(s)
import subprocess,sys
r=subprocess.run([sys.executable,p],capture_output=True,text=True);print(r.returncode,r.stdout,r.stderr)
