import os,sqlite3,pandas as pd
con=sqlite3.connect(os.path.join(os.environ['AGENT_DATA_DIR'],'nta_brooklyn.gpkg'))
print(pd.read_sql('pragma table_info(nta_brooklyn)',con).to_string(index=False))
print(pd.read_sql('select * from nta_brooklyn limit 3',con).drop(columns=['geom']).to_string(index=False))