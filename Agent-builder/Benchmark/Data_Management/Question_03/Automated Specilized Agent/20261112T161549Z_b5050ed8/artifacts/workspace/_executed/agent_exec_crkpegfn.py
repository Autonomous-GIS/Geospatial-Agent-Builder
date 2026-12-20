import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text().splitlines()
for a,b in [(20,40),(90,140),(160,200),(240,300),(350,385)]:
 print('\nLINES',a,b)
 for i in range(a-1,min(b,len(s))): print(f'{i+1}: {s[i]}')