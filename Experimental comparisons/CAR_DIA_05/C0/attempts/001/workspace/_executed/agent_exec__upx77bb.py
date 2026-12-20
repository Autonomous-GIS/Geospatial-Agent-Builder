import os
w=os.environ['AGENT_WORKSPACE']; p=w+'/analysis.py'; s=open(p).read().replace('Equal-count classes (8 counties each); lower values are not proof of inadequate service.','Five county quantiles (7–8 counties per class); lower values are not proof of inadequate service.')
open(p,'w').write(s)
p=w+'/decision_note.md'; s=open(p).read().replace('grouped into equal-count quintiles (eight counties each).','grouped into five near-equal-count classes (7–8 counties each).').replace('The quintiles are relative to these 39 counties','The five quantile classes are relative to these 39 counties')
open(p,'w').write(s)
