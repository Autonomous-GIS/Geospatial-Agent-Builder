import subprocess,os
p=subprocess.run(['python','analysis.py'],cwd=os.environ['AGENT_WORKSPACE'],capture_output=True,text=True,timeout=300)
print(p.returncode,p.stdout,p.stderr[:2000])