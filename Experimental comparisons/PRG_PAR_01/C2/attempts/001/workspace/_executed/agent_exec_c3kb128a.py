import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'nearest_hospital.py'
for i,l in enumerate(p.read_text().splitlines(),1):
 if 'replace' in l: print(i,repr(l))