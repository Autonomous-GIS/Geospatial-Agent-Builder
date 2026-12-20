import os, json, sqlite3, pandas as pd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
f=D/'facilities_brooklyn.csv'; df=pd.read_csv(f, low_memory=False)
print('rows cols',df.shape)
print('dtypes',df.dtypes.astype(str).to_dict())
print('null_pct', (df.isna().mean()*100).round(1).to_dict())
for col in ['boro','borocode','facgroup','facsubgrp','factype','facdomain','optype','overlevel','servarea','datasource']:
 print('\n',col, 'unique',df[col].nunique(dropna=False))
 print(df[col].value_counts(dropna=False).head(18).to_dict())
print('\nuid duplicates',df.uid.duplicated().sum(),'all duplicates rows',df.duplicated().sum())
print('city values',df.city.value_counts(dropna=False).head(10).to_dict())
print('boro codes',df.borocode.value_counts(dropna=False).to_dict())
print('coord ranges',df[['latitude','longitude','xcoord','ycoord']].agg(['min','max']).to_dict())
print('geometry samples',df.geometry.head(3).tolist())
# gpkg schema info
c=sqlite3.connect(D/'schools_brooklyn.gpkg')
print('\nSchool schema',c.execute('pragma table_info(schools_brooklyn)').fetchall())
print('school count',c.execute('select count(*) from schools_brooklyn').fetchone())
print('school sample',c.execute('select * from schools_brooklyn limit 2').fetchall())
print('school field nulls not evaluated')
