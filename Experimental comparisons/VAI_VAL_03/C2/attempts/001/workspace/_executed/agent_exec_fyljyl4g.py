import os,subprocess
p=subprocess.run(['python','analysis.py'],cwd=os.environ['AGENT_WORKSPACE'],text=True,capture_output=True)
print('exit',p.returncode); print(p.stdout); print(p.stderr)
