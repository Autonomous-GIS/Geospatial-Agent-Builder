p='/tmp/gis_run_he59m_d4/workspace/analysis.py'
s=open(p).read().replace('pinal_acs = acs.loc[(acs["state"] == 4) & (acs["county"] == 21)].copy()','pinal_acs = acs.loc[(acs["state"] == 4) & (acs["county"] == 21)].copy().drop(columns=["GEOID"])')
open(p,'w').write(s)
import subprocess,os
r=subprocess.run(['python',p],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr[:1000])