import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,'-m','unittest','-v','test_developed_area.py'],cwd=ws,capture_output=True,text=True,env=os.environ)
print(p.stdout); print(p.stderr); print('exit',p.returncode)
