import os, subprocess
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read(); print(s[s.index('hospitals = pd.read_csv'):s.index('if hospitals.empty')])
r=subprocess.run(['python',p],capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout,'stderr',r.stderr)