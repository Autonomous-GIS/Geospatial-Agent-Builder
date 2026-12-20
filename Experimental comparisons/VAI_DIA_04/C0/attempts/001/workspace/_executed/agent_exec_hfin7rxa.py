import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE']; env=os.environ.copy(); env['AGENT_DATA_DIR']=os.environ['AGENT_DATA_DIR']; env['AGENT_WORKSPACE']=ws
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],env=env,capture_output=True,text=True,timeout=180)
print(r.returncode,r.stdout,r.stderr[:1000])
for f in ['road_length_diagnosis.csv','decision_note.md','analysis.py']:
 p=os.path.join(ws,f); print(f,os.path.getsize(p))
print(open(os.path.join(ws,'road_length_diagnosis.csv')).read())
n=open(os.path.join(ws,'decision_note.md')).read(); print('wordcount',len(n.split()));print(n)