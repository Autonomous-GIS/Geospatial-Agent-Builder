import geopandas as gpd, os, pandas as pd, sqlite3
base=os.environ['AGENT_DATA_DIR']; county=gpd.read_file(os.path.join(base,'counties.geojson'))
r=county[county.NAME.str.lower()=='centre']
print(r[['GEOID','NAME','CENSUSAREA']].to_string(index=False))
p=os.path.join(base,'roads_pa.gpkg'); c=sqlite3.connect(p)
print('county codes',c.execute("select county_geoid,count(*) from roads where county_geoid like '%42027%' group by 1").fetchall())
print('counts center',c.execute("select count(*) from roads where county_geoid='42027'").fetchone())
print('distinct attrs',c.execute("select RTTYP,MTFCC,count(*) from roads where county_geoid='42027' group by 1,2 order by 3 desc").fetchall())
print('duplicate ids',c.execute("select count(*) from (select LINEARID from roads where county_geoid='42027' group by LINEARID having count(*)>1)").fetchone())