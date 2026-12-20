from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
for i,l in enumerate(s.splitlines()[120:145],121): print(i,l)
