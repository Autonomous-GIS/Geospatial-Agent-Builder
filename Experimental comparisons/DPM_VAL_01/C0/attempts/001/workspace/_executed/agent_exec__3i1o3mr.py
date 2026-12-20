import os, pandas as pd, sqlite3
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D): print(f, os.path.getsize(os.path.join(D,f)))
p=os.path.join(D,'acs_fl.csv')
# sample/header/chunks
x=pd.read_csv(p,nrows=5); print('ACS columns',list(x.columns)); print(x.to_string(index=False)); print('dtypes',x.dtypes.astype(str).to_dict())
conn=sqlite3.connect(os.path.join(D,'tracts_fl.gpkg'))
print('contents',pd.read_sql('select * from gpkg_contents',conn).to_string(index=False)); print('geom',pd.read_sql('select * from gpkg_geometry_columns',conn).to_string(index=False)); print('tables',pd.read_sql("select name,sql from sqlite_master where type='table'",conn).to_string(index=False)[:4000])