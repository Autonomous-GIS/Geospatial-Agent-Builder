import os, subprocess, sys
p=subprocess.run([sys.executable,'-m','pytest','-q','test_analysis.py'],cwd=os.environ['AGENT_WORKSPACE'],text=True,capture_output=True)
print(p.returncode,p.stdout,p.stderr)
