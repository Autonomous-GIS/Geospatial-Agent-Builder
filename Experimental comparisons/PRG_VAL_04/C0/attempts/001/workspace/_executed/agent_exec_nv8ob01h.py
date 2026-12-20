import pandas as pd, os, sqlite3
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv')
df=pd.read_csv(p,nrows=5)
print(df.columns.tolist());print(df.to_string(index=False))
con=sqlite3.connect(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_pa.gpkg'))
print(con.execute("select table_name,data_type from gpkg_contents").fetchall())
for t,typ in con.execute('select table_name,data_type from gpkg_contents'):
 print(t, con.execute(f'pragma table_info("{t}")').fetchall()[:30])