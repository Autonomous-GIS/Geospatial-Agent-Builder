import os,csv, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for name in ('results.csv','decision_note.md','analysis.py'):
 p=w/name; print(name,p.exists(),p.stat().st_size)
print((w/'results.csv').read_text())
print('note words',len((w/'decision_note.md').read_text().split()))
