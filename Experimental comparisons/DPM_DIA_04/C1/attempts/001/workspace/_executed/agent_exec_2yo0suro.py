import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py';s=open(p).read().replace('out.append("missing_or_blank_LINEARID)','out.append("missing_or_blank_LINEARID")').replace('out.append("duplicate_LINEARID)','out.append("duplicate_LINEARID")');open(p,'w').write(s)
import subprocess
r=subprocess.run(['python',p],capture_output=True,text=True,env=os.environ,timeout=120)
print(r.returncode,r.stdout,r.stderr[:1000])