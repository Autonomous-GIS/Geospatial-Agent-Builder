import os,pandas as pd, pathlib, json, numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); print('files',[(p.name,p.stat().st_size) for p in w.iterdir() if p.name in {'site_summary.csv','decision_note.md','analysis.py','skill_task_state.json'}])
s=pd.read_csv(w/'site_summary.csv'); print(s.to_string(index=False)); print('\nNOTE:');print((w/'decision_note.md').read_text())