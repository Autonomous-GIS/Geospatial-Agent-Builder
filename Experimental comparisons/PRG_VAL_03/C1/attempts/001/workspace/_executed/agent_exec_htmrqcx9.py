import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
for args in [['--test'], []]:
 p=subprocess.run([sys.executable,os.path.join(ws,'analysis.py'),*args],capture_output=True,text=True)
 print('ARGS',args,'EXIT',p.returncode,'OUT\n',p.stdout,'ERR\n',p.stderr)
