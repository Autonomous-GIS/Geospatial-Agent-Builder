import os, subprocess, sys
W=os.environ['AGENT_WORKSPACE']
env=os.environ.copy()
for cmd in [[sys.executable,'analysis.py'],[sys.executable,'-m','pytest','-q','test_analysis.py']]:
 p=subprocess.run(cmd,cwd=W,env=env,text=True,capture_output=True); print('$',' '.join(cmd),'exit',p.returncode); print(p.stdout); print(p.stderr[:3000])
