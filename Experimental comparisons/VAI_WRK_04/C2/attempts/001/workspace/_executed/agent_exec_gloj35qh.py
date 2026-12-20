import os
s=open(os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')).read()
for l in s.splitlines():
 if 'm=(' in l or 'geometry_window' in l or 'valid' in l and 'county' in l:print(l)