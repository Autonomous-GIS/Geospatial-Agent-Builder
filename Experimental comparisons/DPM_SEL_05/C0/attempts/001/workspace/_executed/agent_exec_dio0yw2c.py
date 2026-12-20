import os,subprocess,sys
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[:3000])