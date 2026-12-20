import os,subprocess,sys,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,'analysis.py','--data-dir',os.environ['AGENT_DATA_DIR'],'--output',str(w)],cwd=w,capture_output=True,text=True)
print('analysis',r.returncode,r.stdout,r.stderr[:1000])
r2=subprocess.run([sys.executable,'-m','pytest','-q'],cwd=w,capture_output=True,text=True)
print('pytest',r2.returncode,r2.stdout,r2.stderr[:2000])
