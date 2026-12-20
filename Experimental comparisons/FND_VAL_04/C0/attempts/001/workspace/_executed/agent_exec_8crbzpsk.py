import pandas as pd,os
w=os.environ['AGENT_WORKSPACE']; r=pd.read_csv(w+'/length_reconciliation.csv'); a=pd.read_csv(w+'/tract_road_accounts.csv')
print(r[['method','length_km','length_miles','difference_from_recommended_km','difference_from_recommended_pct']].to_string(index=False))
print('account row count',len(a),'sum rawfeature',a.source_feature_intersection_km.sum(),'raw union',a.unique_linework_raw_overlay_km.sum(),'recommended',a.boundary_deduplicated_km.sum(),'adjust sum',a.boundary_and_gap_adjustment_km.sum())
print('miles recommended',a.boundary_deduplicated_miles.sum(),'tract min/max',a.boundary_deduplicated_km.min(),a.boundary_deduplicated_km.max(),'zero tract rows',sum(a.boundary_deduplicated_km==0))
print('files',[(x,os.path.getsize(os.path.join(w,x))) for x in ['tract_road_accounts.csv','length_reconciliation.csv']])