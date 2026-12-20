import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
p=subprocess.run([sys.executable,'-m','pytest','-q',ws+'/test_analysis.py'],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr)