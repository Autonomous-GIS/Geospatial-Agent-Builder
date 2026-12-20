from pathlib import Path
import os, pandas as pd, json, subprocess, sys
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
print('workspace',w,'inputs',[(p.name,p.stat().st_size) for p in d.iterdir() if p.is_file()])
for n in ['results.csv','decision_note.md','analysis.py','test_analysis.py','skill_task_state.json']:
 p=w/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
print('note words',len((w/'decision_note.md').read_text().split()))
r=pd.read_csv(w/'results.csv',dtype={'GEOID':str,'nearest_hospital_id':str})
print('rows',len(r),'unique',r.GEOID.nunique(),'nulls',int(r.isna().sum().sum()),'ties',r.tied_nearest_count.value_counts().to_dict())
p=subprocess.run([sys.executable,'-m','pytest','-q','test_analysis.py'],cwd=w,capture_output=True,text=True)
print('pytest',p.returncode,p.stdout,p.stderr)
print('note:\n',(w/'decision_note.md').read_text())