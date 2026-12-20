from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text().replace('    tract_df = tracts.drop(columns="geometry").merge(mindist, on="GEOID", how="left", validate="one_to_one")\n','');p.write_text(s)
import subprocess,sys
q=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,timeout=300);print(q.returncode,q.stdout[-1800:],q.stderr[-1000:])