import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py');s=open(p).read();s=s.replace('cand["acs_geoid_agrees_with_components"] = cand["GEOID"].eq(acs_expected)','cand["acs_geoid_agrees_with_components"] = cand["GEOID"].eq(acs_expected).fillna(False)')
open(p,'w').write(s)
import subprocess,sys
x=subprocess.run([sys.executable,p],capture_output=True,text=True);print(x.returncode,x.stdout,x.stderr[:1000])