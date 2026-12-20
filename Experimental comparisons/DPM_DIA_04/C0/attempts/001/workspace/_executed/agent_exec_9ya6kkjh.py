import sqlite3,os
c=sqlite3.connect(os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg'))
for col in ['FULLNAME','RTTYP','MTFCC','state_code']:
 q=f'''select count(*) from (select LINEARID from roads group by LINEARID having count(*)>1 and count(distinct {col})>1)'''
 print(col,c.execute(q).fetchone()[0])
print(c.execute('''select a.LINEARID,a.fid,a.county_geoid,a.FULLNAME,a.RTTYP,a.MTFCC,b.fid,b.county_geoid,b.FULLNAME,b.RTTYP,b.MTFCC from roads a join roads b on a.LINEARID=b.LINEARID and a.fid<b.fid limit 8''').fetchall())