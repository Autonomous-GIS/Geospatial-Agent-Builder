import subprocess, os
r=subprocess.run(['python','analysis.py'],capture_output=True,text=True,env=os.environ)
print(r.returncode); print(r.stdout); print(r.stderr[:1000]); print('wordcount',len(open('decision_note.md').read().split()))