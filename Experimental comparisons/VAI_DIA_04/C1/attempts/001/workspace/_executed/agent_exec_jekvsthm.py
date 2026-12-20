import os, subprocess
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('partial_count = int((intersects & ((full_m - full_m.where(valid, 0) - 0) > -1e100)).sum())\n','')
open(p,'w').write(s)
r=subprocess.run(['python',p],capture_output=True,text=True,timeout=180)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[:1500])
for f in ['road_length_diagnosis.csv','decision_note.md']:
 q=os.path.join(os.environ['AGENT_WORKSPACE'],f)
 print(f,os.path.getsize(q),open(q).read()[:1200])