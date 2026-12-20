import os, subprocess,sys
p=subprocess.run([sys.executable,os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True)
s=p.stdout; i=s.find('DIAGNOSTICS'); print(s[i:])