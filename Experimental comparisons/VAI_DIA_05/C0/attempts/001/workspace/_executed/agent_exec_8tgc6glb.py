import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'decision_note.md')
s=open(p).read().replace('about **78%** of shared dates','**76.5%** of shared dates')
open(p,'w').write(s)
print(len(s.split()),os.path.getsize(p))