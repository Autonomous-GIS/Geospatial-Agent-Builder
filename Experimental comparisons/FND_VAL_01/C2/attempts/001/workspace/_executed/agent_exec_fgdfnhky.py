import sqlite3,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg'); con=sqlite3.connect(p)
for tab in ['gpkg_contents','gpkg_metadata','gpkg_metadata_reference']:
 try:
  cur=con.execute(f'SELECT * FROM {tab}'); rows=cur.fetchall(); print(tab,'cols',[d[0] for d in cur.description],'rows',len(rows)); print(rows[:3])
 except Exception as e: print(tab,e)
con.close()
# Calculate comparison metrics
tract=4559748; county=4673096; diff=tract-county
print('tract-county',diff,'tract relative county %',diff/county*100,'tract/county%',tract/county*100,'ratio',tract/county)