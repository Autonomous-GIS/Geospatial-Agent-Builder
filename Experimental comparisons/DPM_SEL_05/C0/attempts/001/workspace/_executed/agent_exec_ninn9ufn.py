import os,subprocess,sys,re
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True)
n=open(w+'/decision_note.md').read()
print(r.returncode,r.stdout,r.stderr)
print(n[-800:]); print('wordcount',len(re.findall(r"\b[\w'-]+\b",n)))