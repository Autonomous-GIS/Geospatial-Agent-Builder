import subprocess, os
p=subprocess.run(['python','analysis.py'],capture_output=True,text=True,env=os.environ)
print('exit',p.returncode); print(p.stdout); print(p.stderr[:3000])