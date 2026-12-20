import os, sqlite3, pandas as pd, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
csv=D/'facilities_brooklyn.csv'; gpkg=D/'nta_brooklyn.gpkg'
df=pd.read_csv(csv, nrows=10)
print('CSV header/sample')
print(df.to_string(index=False))
print('\nCSV columns/dtypes sample')
print(df.dtypes.to_dict())
print('\nGPKG tables')
con=sqlite3.connect(gpkg)
print(pd.read_sql_query("select table_name,data_type,identifier,srs_id from gpkg_contents",con).to_string(index=False))
print('\ngeometry columns')
print(pd.read_sql_query('select * from gpkg_geometry_columns',con).to_string(index=False))