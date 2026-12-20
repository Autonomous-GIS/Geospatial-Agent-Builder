import os, subprocess, sys, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); env=os.environ.copy(); env['PYTHONPATH']=str(ws)
r=subprocess.run([sys.executable,'-m','unittest','-v','test_nearest.py'],cwd=ws,env=env,text=True,capture_output=True)
print('exit',r.returncode); print(r.stdout); print(r.stderr)
