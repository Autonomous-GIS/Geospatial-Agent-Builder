import sqlite3,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg'); c=sqlite3.connect(p)
print(c.execute('select count(*),count(distinct LINEARID),sum(case when LINEARID is null or LINEARID="" then 1 else 0 end) from roads').fetchone())
print(c.execute('select LINEARID,count(*) n from roads group by LINEARID having n>1 order by n desc limit 20').fetchall())
print(c.execute('select count(*) from (select LINEARID from roads group by LINEARID having count(*)>1)').fetchone())