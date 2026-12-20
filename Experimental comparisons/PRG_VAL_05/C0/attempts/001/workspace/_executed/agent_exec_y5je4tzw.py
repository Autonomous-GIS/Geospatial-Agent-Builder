import os, subprocess,sys
w=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,'analysis.py'],cwd=w,text=True,capture_output=True,timeout=300)
print('script',p.returncode,p.stdout,p.stderr[-1000:])
t=subprocess.run([sys.executable,'-m','unittest','-v','test_analysis.py'],cwd=w,text=True,capture_output=True,timeout=300)
print('tests',t.returncode,t.stdout,t.stderr)
