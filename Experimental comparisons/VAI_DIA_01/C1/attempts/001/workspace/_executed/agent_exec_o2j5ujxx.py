import os,csv
ws=os.environ['AGENT_WORKSPACE']
for f in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']:
 p=os.path.join(ws,f); print(f,os.path.getsize(p))
print(open(os.path.join(ws,'coverage_audit.csv')).read())
note=open(os.path.join(ws,'decision_note.md')).read(); print('note_words',len(note.split())); print(note[:300])