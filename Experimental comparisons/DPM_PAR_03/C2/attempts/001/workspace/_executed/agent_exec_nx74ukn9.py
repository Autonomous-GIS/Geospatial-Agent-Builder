import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr[:2000])