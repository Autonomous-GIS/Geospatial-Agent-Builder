import os
W=os.environ['AGENT_WORKSPACE']
for n in ['population_reach.csv','coverage.gpkg','decision_note.md']:
 print(n,os.path.getsize(os.path.join(W,n)))
print(open(os.path.join(W,'decision_note.md')).read().split('Reliability and use')[1].split('## Deliverables')[0])