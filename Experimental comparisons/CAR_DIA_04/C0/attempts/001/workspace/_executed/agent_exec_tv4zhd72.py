import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('cols = ["GEOID", "NAME_x",','cols = ["GEOID_x", "NAME_x",').replace('{"GEOID":"GEOID", "NAME_x":"tract_name"}', '{"GEOID_x":"GEOID", "NAME_x":"tract_name"}')
open(p,'w').write(s)
import subprocess
r=subprocess.run(['python',p],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-2000:])