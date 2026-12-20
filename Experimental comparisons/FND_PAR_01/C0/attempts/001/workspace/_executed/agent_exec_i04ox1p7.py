import os, pandas as pd, json, sqlite3
D=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(D+'/hospitals.csv'); print(h.shape); print(h.columns.tolist()); print(h.head(3).to_string())
con=sqlite3.connect(D+'/roads_tx.gpkg'); print(con.execute('select table_name,srs_id from gpkg_contents').fetchall()); print(con.execute('select table_name,column_name,srs_id from gpkg_geometry_columns').fetchall());
