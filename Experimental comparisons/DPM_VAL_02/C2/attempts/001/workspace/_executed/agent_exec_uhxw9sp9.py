import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'review_notes.md'; t=p.read_text();
for line in t.splitlines():
 if 'CSV does not' in line or 'including an explicit source CRS' in line: print(line)
