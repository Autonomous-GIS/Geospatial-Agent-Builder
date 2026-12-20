import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read();
for line in s.splitlines():
 if 'zx0' in line or 'zy0' in line or 'in_detail' in line or 'detail=' in line: print(line)
