import subprocess,os
p=subprocess.run(['python','analysis.py'],cwd=os.environ['AGENT_WORKSPACE'],capture_output=True,text=True,timeout=300)
print('return',p.returncode,'out',p.stdout,'err',p.stderr[:5000])