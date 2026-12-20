import os
p=os.environ['AGENT_WORKSPACE']+'/decision_note.md';s=open(p).read().replace('even though more than 98% of each county’s estimated population is within 25 km.','although more than 98% of estimated population in each county is in tracts with a representative point within 25 km.')
# account ascii apostrophe if existing
s=s.replace("even though more than 98% of each county's estimated population is within 25 km.","although more than 98% of estimated population in each county is in tracts with a representative point within 25 km.")
open(p,'w').write(s)
print(len(s.split()))
