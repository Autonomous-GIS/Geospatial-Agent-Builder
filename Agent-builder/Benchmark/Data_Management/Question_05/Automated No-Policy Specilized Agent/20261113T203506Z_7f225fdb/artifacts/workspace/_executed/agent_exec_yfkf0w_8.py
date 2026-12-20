import pandas as pd, os, sqlite3, json
base=os.environ['AGENT_DATA_DIR']
csv=os.path.join(base,'facilities_brooklyn.csv'); gpkg=os.path.join(base,'nta_brooklyn.gpkg')
df=pd.read_csv(csv, low_memory=False)
print('csv shape',df.shape,'columns',list(df.columns))
print(df.dtypes.to_string())
print('sample\n',df.head(5).to_string(index=False))
print('null pct\n', (df.isna().mean()*100).round(1).to_dict())
con=sqlite3.connect(gpkg)
print('gpkg contents',pd.read_sql('select table_name,data_type,srs_id,min_x,min_y,max_x,max_y from gpkg_contents',con).to_dict('records'))
print('geometry',pd.read_sql('select * from gpkg_geometry_columns',con).to_dict('records'))
for table in pd.read_sql('select table_name from gpkg_contents',con).table_name:
 print(table, pd.read_sql(f'pragma table_info("{table}")',con).to_dict('records'))
