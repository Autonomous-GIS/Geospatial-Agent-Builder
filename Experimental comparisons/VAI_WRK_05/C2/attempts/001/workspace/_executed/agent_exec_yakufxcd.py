import os
W=os.environ['AGENT_WORKSPACE']; p=W+'/analysis.py'; s=open(p).read()
s=s.replace('population_share_within_10km_recorded_open','population_share_in_tracts_origin_within_10km_recorded_open')
s=s.replace('population_share_within_25km_recorded_open','population_share_in_tracts_origin_within_25km_recorded_open')
open(p,'w').write(s)
n=W+'/decision_note.md'; t=open(n).read();t=t.replace('Estimated population within 10 km is 94.9% versus 81.9%.','94.9% versus 81.9% of estimated population is in tracts whose representative point is within 10 km.')
open(n,'w').write(t)
