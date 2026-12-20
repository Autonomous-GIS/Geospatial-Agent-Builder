import os, pathlib, geopandas as gpd, pyogrio
base=pathlib.Path(os.environ['AGENT_DATA_DIR'])
c=gpd.read_file(base/'counties.geojson',where="GEOID='04013'")
print('county',len(c), c.crs, c[['GEOID','NAME','CENSUSAREA']].to_dict('records'), c.total_bounds if len(c) else None)
print('geo metadata', pyogrio.read_info(base/'roads_az.gpkg'))
# summaries SQL-ish geopandas filters
for w in ["county_geoid = '04013'", "state_code = 'AZ'", None]:
 try:
  r=gpd.read_file(base/'roads_az.gpkg',where=w,columns=['LINEARID','RTTYP','MTFCC','county_geoid'],rows=0) if w else None
  print(w,'empty sample rows', len(r) if r is not None else None)
 except Exception as e: print(type(e).__name__,e)
import sqlite3
con=sqlite3.connect(f"file:{base/'roads_az.gpkg'}?mode=ro",uri=True)
print(con.execute('select county_geoid,count(*) from roads group by county_geoid order by count(*) desc limit 10').fetchall())
print('04013 grouped',con.execute("select RTTYP,MTFCC,count(*) from roads where county_geoid='04013' group by 1,2 order by 3 desc limit 15").fetchall())
print('extent',con.execute('select min(minx),min(miny),max(maxx),max(maxy) from rtree_roads_geom').fetchone())
