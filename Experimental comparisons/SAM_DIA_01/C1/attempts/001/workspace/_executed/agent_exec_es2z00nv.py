import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'tract_road_method_comparison.csv'))
for c in ['midpoint_change_pct','max_overlap_change_pct']:
 i=x[c].abs().idxmax();print(c, x.loc[i,['tract_geoid',c]].to_dict())
