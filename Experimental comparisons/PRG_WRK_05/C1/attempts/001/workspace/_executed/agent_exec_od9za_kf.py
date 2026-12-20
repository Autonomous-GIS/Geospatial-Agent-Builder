import os,sys,subprocess,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
# Execute exactly the published program using environment defaults.
r=subprocess.run([sys.executable,str(w/'analysis.py')],cwd=w,text=True,capture_output=True,env=os.environ.copy())
print('analysis rc',r.returncode,'stdout:\n',r.stdout,'stderr:',r.stderr[:1000])
t=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_analysis.py')],cwd=w,text=True,capture_output=True,env=os.environ.copy())
print('pytest rc',t.returncode,'stdout:',t.stdout,'stderr:',t.stderr[:1000])
# Artifact inventory and word count
for name in ['results.csv','decision_note.md','analysis.py','test_analysis.py']:
 p=w/name;print(name,p.exists(),p.stat().st_size if p.exists() else None)
print('note_words',len((w/'decision_note.md').read_text().split()))
