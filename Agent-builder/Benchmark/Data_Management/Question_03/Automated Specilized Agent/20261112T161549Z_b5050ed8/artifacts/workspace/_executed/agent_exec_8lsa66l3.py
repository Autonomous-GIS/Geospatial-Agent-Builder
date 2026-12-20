import os, sqlite3, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(D/'facilities_brooklyn.csv', low_memory=False)
con=sqlite3.connect(D/'nta_brooklyn.gpkg')
print('rows/cols:',df.shape)
print('columns:',list(df.columns))
print('dupe uid',df.uid.duplicated().sum(),'uid null',df.uid.isna().sum())
print('boro counts',df.boro.value_counts(dropna=False).to_dict(),'borocode',df.borocode.value_counts(dropna=False).to_dict())
print('geom samples',df.geometry.head(3).tolist())
print('null counts:',df.isna().sum().sort_values(ascending=False).head(12).to_dict())
print('gpkg layers:')
for row in con.execute('select table_name,srs_id from gpkg_contents where data_type="features"'):
 t,srs=row
 cols=con.execute(f'pragma table_info("{t}")').fetchall()
 n=con.execute(f'select count(*) from "{t}"').fetchone()[0]
 print(t,n,srs,[(x[1],x[2]) for x in cols])
print('source file dates,size:',[(p.name,p.stat().st_size) for p in D.iterdir() if p.is_file()])
