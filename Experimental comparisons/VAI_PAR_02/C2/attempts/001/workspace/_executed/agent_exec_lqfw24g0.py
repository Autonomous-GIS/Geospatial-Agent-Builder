import os,pathlib,pandas as pd,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); out=pd.read_csv(W/'miami_facility_sensitivity.csv'); p=out.pivot(index='GEOID',columns='eligibility_definition',values='nearest_distance_km')
diff=p.open_general_acute-p.all_recorded
print('All vs acute-only: changed tracts',int((diff>1e-6).sum()),'/',len(diff),'max delta km',diff.max(),'max tract',diff.idxmax(),'median increase',diff.median(),'p90 increase',diff.quantile(.9),'mean increase',diff.mean())
for a,b in [('all_recorded','open_any_type'),('open_any_type','open_general_acute_or_children'),('open_general_acute_or_children','open_general_acute')]:
 d=p[b]-p[a]; print(a,'to',b,'changed',int((d>1e-6).sum()),'max',d.max(),'mean',d.mean())
print('columns',out.columns.tolist())
