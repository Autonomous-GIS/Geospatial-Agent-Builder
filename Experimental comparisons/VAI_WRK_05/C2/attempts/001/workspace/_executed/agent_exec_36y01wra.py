import os,subprocess,sys
W=os.environ['AGENT_WORKSPACE'];p=subprocess.run([sys.executable,W+'/analysis.py',os.environ['AGENT_DATA_DIR'],W],capture_output=True,text=True,timeout=300)
print('exit',p.returncode);print(p.stdout[-1700:]);print(p.stderr[-1000:])