import os,subprocess,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; r=subprocess.run(['python',ws+'/analysis.py'],capture_output=True,text=True,timeout=180)
print('run',r.returncode,r.stdout.strip(),r.stderr[-400:])
for f in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=os.path.join(ws,f);print(f,os.path.getsize(p))
print(pd.read_csv(ws+'/map_data.csv').to_string(index=False))
note=open(ws+'/decision_note.md').read();print('note words',len(note.split()));print(note)