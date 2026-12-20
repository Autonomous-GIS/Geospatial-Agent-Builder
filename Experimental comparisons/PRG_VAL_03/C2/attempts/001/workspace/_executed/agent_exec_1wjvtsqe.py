import os, pathlib, pandas as pd, geopandas as gpd, json, subprocess, sys, hashlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for name in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=w/name; print(name, p.exists(), p.stat().st_size if p.exists() else None)
print('csv:\n',(w/'results.csv').read_text())
print('note words',len((w/'decision_note.md').read_text().split()))
print('note:\n',(w/'decision_note.md').read_text())
