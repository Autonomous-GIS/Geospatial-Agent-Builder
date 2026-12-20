import os,pandas as pd
from pathlib import Path
D=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'travis_clustering_robustness.csv',dtype={'GEOID':str})
a=D[D.neighbor_definition.eq('queen_contiguity')].set_index('GEOID'); b=D[D.neighbor_definition.eq('knn6_centroid')].set_index('GEOID')
print('Agreement FDR label exact',int((a.local_cluster_fdr_05==b.local_cluster_fdr_05).sum()),'/',len(a),((a.local_cluster_fdr_05==b.local_cluster_fdr_05).mean()))
for label in ['low-low','high-high','high-low','low-high']:
 A=set(a.index[a.local_cluster_fdr_05.eq(label)]);B=set(b.index[b.local_cluster_fdr_05.eq(label)])
 print(label,len(A),len(B),len(A&B), 'jaccard',len(A&B)/len(A|B) if A|B else None)
print('queen local p min/max',a.local_pseudo_p.min(),a.local_pseudo_p.max(),'knn',b.local_pseudo_p.min(),b.local_pseudo_p.max())
print('weight mean?',a.neighbor_count.describe().to_dict(),b.neighbor_count.describe().to_dict())