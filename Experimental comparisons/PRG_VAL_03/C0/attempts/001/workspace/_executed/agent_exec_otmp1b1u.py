import os
p=os.environ['AGENT_WORKSPACE']+'/decision_note.md'
s=open(p).read().replace('This input has no external OPEN point within 10 km; external locations were still eligible and checked.', 'One OPEN record is outside the county geometry but within 10 km, and is included in both buffers; it is recorded as Pima County in the source table, so externality is determined spatially, not from the county label.')
open(p,'w').write(s)
print('words',len(s.split())); print(s)