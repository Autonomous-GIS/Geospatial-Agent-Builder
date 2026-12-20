import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,ws+'/analysis.py'],capture_output=True,text=True);print(p.returncode,p.stdout,p.stderr[:1500]);