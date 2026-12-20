import os,csv
w=os.environ['AGENT_WORKSPACE']
for f in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=os.path.join(w,f); print(f,os.path.getsize(p))
print(open(os.path.join(w,'map_data.csv')).read())
note=open(os.path.join(w,'decision_note.md')).read(); print('note words',len(note.split()))
print(note)