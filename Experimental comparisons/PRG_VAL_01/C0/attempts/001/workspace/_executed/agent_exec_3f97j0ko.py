import os,subprocess,sys,json
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(w,'test_pa_tract_acs.py')],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout);print('stderr',r.stderr)
