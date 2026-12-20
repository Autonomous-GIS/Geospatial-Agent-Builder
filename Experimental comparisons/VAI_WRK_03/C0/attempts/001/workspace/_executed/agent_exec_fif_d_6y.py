import os,subprocess
r=subprocess.run(['python',os.environ['AGENT_WORKSPACE']+'/analysis.py'],capture_output=True,text=True);print(r.returncode,r.stdout,r.stderr)
