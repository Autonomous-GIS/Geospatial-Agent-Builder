import os,pandas as pd
W=os.environ['AGENT_WORKSPACE']; df=pd.read_csv(os.path.join(W,'results.csv'),dtype={'GEOID':str,'hospital_id':str})
print('match rows',df.hospital_id.notna().sum(),'unmatched placeholders',df.hospital_id.isna().sum())
print('facility records',df.loc[df.hospital_id.notna(),['hospital_id','hospital_type']].drop_duplicates().to_string(index=False))
print('multi facility tracts',int((df.drop_duplicates('GEOID').open_hospital_count_within_10km>1).sum()))
print('covered pop share',115416/158576,'inflation pct',40807/115416)
print('unique IDs',df.loc[df.hospital_id.notna(),'hospital_id'].unique())