import subprocess,os
r=subprocess.run(['python','analysis.py'],capture_output=True,text=True,env=os.environ)
print(r.returncode, r.stdout, r.stderr[:1000])