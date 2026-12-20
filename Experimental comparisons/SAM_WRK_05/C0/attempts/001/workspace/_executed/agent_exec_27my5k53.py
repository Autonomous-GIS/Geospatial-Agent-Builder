import os
p=os.environ['AGENT_WORKSPACE']+'/decision_note.md'; s=open(p).read().replace('One qualifying tract not connected to another is omitted from the cluster deliverable by design.','Two qualifying singleton tracts (not connected to another qualifying tract) are omitted from the cluster deliverable by design.')
open(p,'w').write(s); print(len(s.split()))