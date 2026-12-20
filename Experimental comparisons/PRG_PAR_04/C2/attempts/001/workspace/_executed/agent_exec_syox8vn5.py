import os,pathlib,csv,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for name in ('results.csv','decision_note.md'):
 p=w/name; print('\n---',name,'---\n',p.read_text())
print('analysis lines',len((w/'analysis.py').read_text().splitlines()))
