import os,re
w=os.environ['AGENT_WORKSPACE']
for f in ['decision_note.md','analysis.py','road_length_diagnosis.csv']:
 print(f,os.path.getsize(os.path.join(w,f)))
note=open(os.path.join(w,'decision_note.md')).read()
print('words',len(re.findall(r"\b[\w.%-]+\b",note)))
print(note[-500:])