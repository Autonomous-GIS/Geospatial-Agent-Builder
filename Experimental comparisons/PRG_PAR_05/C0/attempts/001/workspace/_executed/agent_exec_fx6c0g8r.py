import os, subprocess,sys
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,'-m','pytest','-q',os.path.join(w,'test_analysis.py')],cwd=w,capture_output=True,text=True);print(r.returncode,r.stdout,r.stderr[:1500])
r2=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],cwd=w,capture_output=True,text=True);print('analysis',r2.returncode,r2.stdout,r2.stderr[:1000])