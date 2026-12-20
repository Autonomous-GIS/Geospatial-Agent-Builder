import os, pandas as pd
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(out/'travis_clustering_robustness.csv',dtype={'GEOID':str})
q=d[d.neighbor_definition.eq('queen_contiguity')].set_index('GEOID'); k=d[d.neighbor_definition.eq('knn6_centroid')].set_index('GEOID')
hq=set(q.index[q.local_cluster_fdr_05.eq('high-high')]); hk=set(k.index[k.local_cluster_fdr_05.eq('high-high')])
shared=sorted(hq&hk); extra=sorted(hk-hq)
print('shared',[(i,q.loc[i,'tract_name']) for i in shared]);print('extra',[(i,k.loc[i,'tract_name']) for i in extra])
