import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'decision_note.md')
s=open(p).read().replace('non-overlapping-with-focal-tract external ring','external ring excluding the focal tract').replace('A very large rural tract (about 1,417 km²)','A very large tract (about 1,417 km²)')
open(p,'w').write(s)
# final basic validation
import pandas as pd
w=os.environ['AGENT_WORKSPACE']; r=pd.read_csv(os.path.join(w,'results.csv'))
print('rows',len(r),'supports',r.support.tolist(),'filters',r.sample_filter.unique().tolist(),'n',r.n_matched_tracts.tolist())
print('all rho positive',bool((r.spearman_rho>0).all()),'note words',len(s.split()))
print('deliverables',[(x,os.path.exists(os.path.join(w,x))) for x in ['results.csv','decision_note.md','analysis.py']])