import sqlite3,os
c=sqlite3.connect(os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg'))
print('dup linears with rows same county?', c.execute('''select count(*) from (select LINEARID from roads group by LINEARID having count(*)>1 and count(distinct county_geoid)=1)''').fetchone())
print('dup groups across counties', c.execute('''select count(*) from (select LINEARID from roads group by LINEARID having count(*)>1 and count(distinct county_geoid)>1)''').fetchone())
print('dupe row pairs county differing',c.execute('''select count(*) from roads a join roads b on a.LINEARID=b.LINEARID and a.fid<b.fid where a.county_geoid<>b.county_geoid''').fetchone())
print('dupe same county sample', c.execute('''select a.LINEARID,a.fid,a.county_geoid,a.FULLNAME,b.fid,b.county_geoid,b.FULLNAME from roads a join roads b on a.LINEARID=b.LINEARID and a.fid<b.fid where a.county_geoid=b.county_geoid limit 8''').fetchall())
