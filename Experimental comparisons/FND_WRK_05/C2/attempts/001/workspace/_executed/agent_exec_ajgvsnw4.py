from pathlib import Path
import os,subprocess,sys
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'
s=p.read_text().replace('r"\\\\.0$"','r"\\.0$"')
p.write_text(s)
print([x for x in s.splitlines() if 'county_fips5' in x][0])
# Execute as a standalone script to validate reproducibility
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print('exit',r.returncode); print(r.stdout); print(r.stderr)
