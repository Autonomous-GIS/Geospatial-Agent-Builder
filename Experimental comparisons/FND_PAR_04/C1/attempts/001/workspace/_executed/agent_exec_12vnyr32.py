import os, pandas as pd, numpy as np
out=os.environ['AGENT_WORKSPACE']; df=pd.read_csv(out+'/road_development_sensitivity.csv')
# QA of nested counts and shares and computed ratios
checks=[]
for c,g in df.groupby('county'):
 g=g.sort_values('distance_threshold_m')
 checks.append((c, bool(g.valid_pixels_near_roads.is_monotonic_increasing), bool(g.developed_pixels_near_roads.is_monotonic_increasing), bool(np.allclose(g.developed_enrichment_vs_county,g.developed_share_near_roads_pct/g.countywide_developed_share_pct)),float(g.countywide_developed_share_pct.iloc[0])))
print(checks)
for r in [100,500,1000]:
 s=df[df.distance_threshold_m==r].set_index('county')
 print(r,'raw Maricopa > Coconino',s.loc['Maricopa','developed_share_near_roads_pct']>s.loc['Coconino','developed_share_near_roads_pct'],'enrichment M/C',s.loc['Maricopa','developed_enrichment_vs_county'],s.loc['Coconino','developed_enrichment_vs_county'])
