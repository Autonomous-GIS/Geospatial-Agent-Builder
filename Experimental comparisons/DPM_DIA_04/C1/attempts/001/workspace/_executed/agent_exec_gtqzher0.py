import os,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; note=open(ws+'/decision_note.md').read(); df=pd.read_csv(ws+'/results.csv')
print('words',len(note.split()),'csv',len(df),df.columns.tolist())
print(note)
print('sample',df.loc[df.exact_geometry_collision,['LINEARID','FULLNAME','geometry_group','exact_geometry_group_size','findings']].head(6).to_string(index=False))
print('collision rows',df.exact_geometry_collision.sum(),'duplicate ids',df.linearid_duplicate.sum(),'county mismatch',df.county_geoid_not_centre.sum())