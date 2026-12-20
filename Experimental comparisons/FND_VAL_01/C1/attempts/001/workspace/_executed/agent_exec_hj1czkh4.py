import os,pandas as pd, sqlite3
p=os.environ['AGENT_DATA_DIR']
for f in ['acs_az.csv','county_population.csv']:
 path=os.path.join(p,f)
 df=pd.read_csv(path,nrows=8)
 print('\n',f,'cols=',df.columns.tolist(),'sample:\n',df.to_string(index=False))
 print('size',os.path.getsize(path))
# gpkg layers metadata via sqlite
path=os.path.join(p,'tracts_az.gpkg'); c=sqlite3.connect(path)
print('\ngpkg content',pd.read_sql('select table_name,data_type,srs_id from gpkg_contents',c).to_dict('records'))
for t, in c.execute('select table_name from gpkg_contents where data_type="features"'):
 print(t, pd.read_sql(f'pragma table_info("{t}")',c)[['name','type']].to_dict('records'))
 print(pd.read_sql(f'SELECT * FROM "{t}" LIMIT 2',c).drop(columns=['geom'],errors='ignore').to_string(index=False))
c.close()