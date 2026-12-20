import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read(); lines=s.splitlines();
for i,l in enumerate(lines):
 if 'str.replace' in l: lines[i]='    return s.astype(str).str.replace(r"\\.0$", "", regex=True).str.zfill(5)'
open(p,'w').write('\n'.join(lines)+'\n'); print([l for l in lines if 'str.replace' in l])