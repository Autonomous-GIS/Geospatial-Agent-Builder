import os,subprocess
ws=os.environ['AGENT_WORKSPACE']; r=subprocess.run(['python',ws+'/analysis.py'],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr[:1000])