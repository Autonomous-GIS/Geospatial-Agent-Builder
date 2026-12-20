import os, pandas as pd, pathlib, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv'
df=pd.read_csv(p,dtype=str,keep_default_na=False)
print('shape',df.shape)
print('columns',len(df.columns))
for col in ['uid','facname','address','city','boro','borocode','latitude','longitude','xcoord','ycoord','bin','bbl','facgroup','facsubgrp','factype','datasource','geometry']:
 print(col,'nonblank',int((df[col].str.strip()!='').sum()),'unique',df[col].nunique(dropna=False),'blank',int((df[col].str.strip()=='').sum()))
print('boro values',df.boro.value_counts().to_dict())
print('uid dup rows',int(df.uid.duplicated(keep=False).sum()), 'uid unique',df.uid.nunique())
for key in [['latitude','longitude'],['xcoord','ycoord'],['address'],['bin'],['bbl'],['facname','address'],['geometry']]:
 print('key',key,'unique',df[key].drop_duplicates().shape[0], 'duplicate rows',int(df.duplicated(key,keep=False).sum()), 'all blanks', int((df[key].apply(lambda r: all(not v.strip() for v in r),axis=1)).sum()))
