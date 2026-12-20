import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'validation.md')
s=open(p).read().replace(f"{23779.594930876487/1609.344:,.3f} mi",f"{23779.594930876487/1.609344:,.3f} mi")
open(p,'w').write(s)
for line in s.splitlines():
 if 'Sum of strict tract' in line: print(line)
