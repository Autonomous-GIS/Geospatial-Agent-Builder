import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'tract_road_method_comparison.csv'))
for c in ['midpoint_change_pct','largest_overlap_change_pct']:
 print(c,'max',x.loc[x[c].idxmax(),['GEOID','clipped_length_km','midpoint_assigned_length_km','largest_overlap_assigned_length_km',c]].to_dict(),'min',x.loc[x[c].idxmin(),['GEOID','clipped_length_km','midpoint_assigned_length_km','largest_overlap_assigned_length_km',c]].to_dict())