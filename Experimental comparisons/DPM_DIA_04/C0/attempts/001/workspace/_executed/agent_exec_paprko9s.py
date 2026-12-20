import os,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv');d=pd.read_csv(p)
print(d.shape, d.linearid_count_in_source.value_counts().to_dict(),d.linearid_count_in_intersection.value_counts().to_dict(),d.LINEARID_conflict_in_intersection.sum())
print('groups',d.loc[d.exact_geometry_group_size>1,'exact_geometry_group'].nunique(),d.loc[d.exact_geometry_group_size>1].shape[0])
print(d.loc[d.exact_geometry_group_size>1,['LINEARID','FULLNAME','RTTYP','county_geoid','exact_geometry_group','exact_geometry_group_size']].head(4).to_string(index=False))
