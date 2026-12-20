import os,sys,subprocess,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
for name in ['results.csv','decision_note.md','analysis.py','test_analysis.py','diagnostics.json']:
 p=w/name; print(name,p.exists(),p.stat().st_size if p.exists() else None)
r=pd.read_csv(w/'results.csv'); d=json.loads((w/'diagnostics.json').read_text())
print('rows',len(r),'columns',list(r.columns),'unique county IDs',r.county_geoid.nunique())
print('note words',len((w/'decision_note.md').read_text().split()))
print('diagnostic reconciliation',d['reconciliation_pass'],d['reconciliation_difference_m'])
cp=subprocess.run([sys.executable,'-m','py_compile',str(w/'analysis.py'),str(w/'test_analysis.py')],capture_output=True,text=True)
t=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_analysis.py')],cwd=w,capture_output=True,text=True)
print('compile',cp.returncode,cp.stderr,'tests',t.returncode,t.stdout.strip())