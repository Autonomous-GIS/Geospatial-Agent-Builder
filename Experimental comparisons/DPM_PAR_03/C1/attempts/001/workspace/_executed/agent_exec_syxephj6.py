import os,pandas as pd,re
r=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(r,'acs_az.csv'),dtype='string')
a['parts_geoid']=a.state.fillna('')+a.county.fillna('')+a.tract.fillna('')
a['geoid_agree']=a.GEOID==a.parts_geoid
print('global agreement',a.geoid_agree.value_counts(dropna=False).to_dict())
bad=a.loc[~a.geoid_agree,['NAME','state','county','tract','GEOID','parts_geoid']]
print('bad count',len(bad));print(bad.to_string(index=False))
# candidate by any Pinal indicator
cand=a[(a.county=='021')|(a.GEOID.str.startswith('04021',na=False))|a.NAME.str.contains('Pinal County',case=False,na=False)]
print('any candidate',len(cand),'county only',sum(cand.county=='021'))
print(cand.loc[~cand.geoid_agree,['NAME','state','county','tract','GEOID','parts_geoid']].to_string(index=False))
print('duplicate geoid globally',a.GEOID.duplicated(keep=False).sum())