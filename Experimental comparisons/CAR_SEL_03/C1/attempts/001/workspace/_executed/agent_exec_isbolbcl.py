import os, subprocess, sys
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True)
print(r.returncode, r.stdout, r.stderr[-3000:])
print([(f,os.path.getsize(w+'/'+f)) for f in ['map.png','map_data.csv','decision_note.md','analysis.py'] if os.path.exists(w+'/'+f)])