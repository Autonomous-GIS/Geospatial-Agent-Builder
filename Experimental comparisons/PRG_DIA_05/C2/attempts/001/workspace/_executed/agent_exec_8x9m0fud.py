import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE'];d=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,'analysis.py','--data-dir',d,'--output',w+'/results.csv'],cwd=w,capture_output=True,text=True)
print('analysis',r.returncode,r.stdout,r.stderr)
t=subprocess.run([sys.executable,'-m','pytest','-q','test_analysis.py'],cwd=w,capture_output=True,text=True)
print('tests',t.returncode,t.stdout,t.stderr)
