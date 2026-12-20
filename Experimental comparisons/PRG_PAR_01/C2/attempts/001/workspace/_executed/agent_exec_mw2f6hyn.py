import os,sys,pathlib,subprocess
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
env=os.environ.copy()
for cmd in ([sys.executable,'-m','unittest','-v','test_nearest.py'],[sys.executable,'nearest_hospital.py']):
 p=subprocess.run(cmd,cwd=w,env=env,text=True,capture_output=True)
 print('$',' '.join(cmd),'\n',p.stdout,p.stderr,'return',p.returncode)
 if p.returncode: raise SystemExit(p.returncode)
