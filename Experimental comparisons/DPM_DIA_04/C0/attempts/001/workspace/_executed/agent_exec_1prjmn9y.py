import sqlite3,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg'); c=sqlite3.connect(p)
print(c.execute('pragma table_info(roads)').fetchall())
print(c.execute('select fid,LINEARID,FULLNAME,RTTYP,MTFCC,state_code,county_geoid from roads where LINEARID in (select LINEARID from roads group by LINEARID having count(*)>1) limit 10').fetchall())
