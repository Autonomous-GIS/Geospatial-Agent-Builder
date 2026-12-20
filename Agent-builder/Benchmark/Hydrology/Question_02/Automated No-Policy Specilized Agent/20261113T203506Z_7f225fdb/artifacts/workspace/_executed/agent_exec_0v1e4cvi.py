import sqlite3,os,pandas as pd
c=sqlite3.connect(os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg'))
print(pd.read_sql_query("select objectid,huc12,name,areaacres,areasqkm,noncontributingareaacres,states,hutype,humod from H02_regional where lower(name) like '%pequea%'",c).to_string(index=False))