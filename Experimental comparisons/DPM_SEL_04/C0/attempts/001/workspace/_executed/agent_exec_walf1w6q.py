from pathlib import Path
import os, subprocess, sys
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'
s=p.read_text().replace('["GEOID", "NAME", "total_population_est", "ineligibility_reason"]','["GEOID", "tract_name_acs", "total_population_est", "ineligibility_reason"]')
p.write_text(s)
q=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print('exit',q.returncode); print(q.stdout); print(q.stderr)
