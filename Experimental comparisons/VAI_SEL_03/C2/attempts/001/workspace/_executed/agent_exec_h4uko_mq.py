import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'tract_location_check.csv'
print(p.open().readline().strip())
for ln in p.open():
 if '8165.02' in ln: print(ln.strip()); break
