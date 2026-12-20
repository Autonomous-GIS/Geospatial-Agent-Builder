import os
w=os.environ['AGENT_WORKSPACE']; f=w+'/analysis.py'; s=open(f).read(); s=s.replace('str.replace(r"\\\\s+County$", "", regex=True)', 'str.replace(r"\\s+County$", "", regex=True)'); open(f,'w').write(s)
# verify matching line
for line in s.splitlines():
 if 'county_name"' in line and 'replace' in line: print(line)
