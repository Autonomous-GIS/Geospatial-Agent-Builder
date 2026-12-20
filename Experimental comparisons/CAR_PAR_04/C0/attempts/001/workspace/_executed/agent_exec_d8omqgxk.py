import os,subprocess
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run(['python',w+'/analysis.py'],capture_output=True,text=True); print(p.returncode);print(p.stdout);print(p.stderr[-3000:])