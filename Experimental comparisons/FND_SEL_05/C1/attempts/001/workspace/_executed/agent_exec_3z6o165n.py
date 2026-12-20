import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read().replace('base = tracts[["GEOID", "NAME"]].merge(acs, on="GEOID", how="left", validate="one_to_one")','base = tracts[["GEOID", "NAMELSAD"]].rename(columns={"NAMELSAD": "tract_name"}).merge(acs, on="GEOID", how="left", validate="one_to_one")')
open(p,'w').write(s)
import subprocess,sys
p2=subprocess.run([sys.executable,p],capture_output=True,text=True,cwd=os.environ['AGENT_WORKSPACE']); print(p2.returncode,p2.stdout,p2.stderr[:500])