import os, pandas as pd, sqlite3
base=os.environ['AGENT_DATA_DIR']
for f in ['acs_az.csv','county_population.csv']:
 p=os.path.join(base,f)
 df=pd.read_csv(p,nrows=5)
 print('\n',f, df.columns.tolist(), '\n',df.to_string(index=False))
con=sqlite3.connect(os.path.join(base,'tracts_az.gpkg'))
print('\ntables',con.execute("select table_name,data_type,srs_id from gpkg_contents").fetchall())
for t, in con.execute("select table_name from gpkg_contents where data_type='features'").fetchall():
 print(t,con.execute(f'pragma table_info("{t}")').fetchall())
 print(con.execute(f'SELECT * FROM "{t}" LIMIT 2').description)
 print(con.execute(f'SELECT * FROM "{t}" LIMIT 2').fetchall())