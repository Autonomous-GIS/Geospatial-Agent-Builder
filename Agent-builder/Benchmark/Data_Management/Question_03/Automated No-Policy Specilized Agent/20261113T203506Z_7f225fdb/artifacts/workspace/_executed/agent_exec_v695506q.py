from pathlib import Path
import os, pandas as pd, sqlite3, json
D=Path(os.environ['AGENT_DATA_DIR'])
g=D/'nta_brooklyn.gpkg'; c=D/'facilities_brooklyn.csv'
con=sqlite3.connect(g)
print('gpkg contents')
print(pd.read_sql_query('select table_name,data_type,identifier,srs_id from gpkg_contents',con).to_string(index=False))
print('geometry cols',pd.read_sql_query('select * from gpkg_geometry_columns',con).to_string(index=False))
print('srs',pd.read_sql_query('select srs_name,srs_id,organization,organization_coordsys_id,definition from gpkg_spatial_ref_sys',con).to_string(index=False))
print('csv headers')
df=pd.read_csv(c,nrows=5)
print(df.dtypes.to_string()); print(df.to_string(index=False))
print('csv rows',sum(1 for _ in open(c))-1)
