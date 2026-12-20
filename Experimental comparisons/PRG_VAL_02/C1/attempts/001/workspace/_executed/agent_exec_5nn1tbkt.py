import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']
for cmd in [[sys.executable,'-m','unittest','-v','test_developed_area.py'],[sys.executable,'compare_developed_area.py']]:
 r=subprocess.run(cmd,cwd=w,text=True,capture_output=True,timeout=240)
 print('CMD',cmd,'EXIT',r.returncode,'\nOUT',r.stdout[-3000:], '\nERR',r.stderr[-1500:])