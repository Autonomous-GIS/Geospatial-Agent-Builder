import os, subprocess
w=os.environ['AGENT_WORKSPACE']
p=subprocess.run(['python','-m','unittest','-v'],cwd=w,capture_output=True,text=True)
print(p.stdout,p.stderr,'exit',p.returncode)
