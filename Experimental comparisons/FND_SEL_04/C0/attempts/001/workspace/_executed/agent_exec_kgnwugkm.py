import sqlite3,os
con=sqlite3.connect(os.environ['AGENT_DATA_DIR']+'/roads_az.gpkg'); print(con.execute('select RTTYP, MTFCC,count(*) from roads group by RTTYP,MTFCC').fetchall())