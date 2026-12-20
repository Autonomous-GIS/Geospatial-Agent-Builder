import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py';s=open(p).read()
s=s.replace('example = collision.sort_values(["geometry_group", "LINEARID"]).groupby("geometry_group", sort=False).head(2)', 'example_groups = collision["geometry_group"].drop_duplicates().head(2)\nexample = collision[collision["geometry_group"].isin(example_groups)].sort_values(["geometry_group", "LINEARID"])')
open(p,'w').write(s)
import subprocess
r=subprocess.run(['python',p],capture_output=True,text=True,env=os.environ,timeout=120)
print(r.returncode,r.stdout,r.stderr[:1000])
print('note bytes',os.path.getsize(os.environ['AGENT_WORKSPACE']+'/decision_note.md'))
