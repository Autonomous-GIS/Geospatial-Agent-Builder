import os,subprocess
ws=os.environ['AGENT_WORKSPACE']; p=subprocess.run(['python',ws+'/analysis.py'],capture_output=True,text=True,timeout=180);print(p.returncode,p.stdout,p.stderr[-2500:])