import os,subprocess
ws=os.environ['AGENT_WORKSPACE'];r=subprocess.run(['python',os.path.join(ws,'analysis.py')],capture_output=True,text=True);print(r.returncode,r.stdout,r.stderr[:1200])