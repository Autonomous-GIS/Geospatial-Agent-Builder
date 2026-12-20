import importlib.util,sqlite3,os
for x in ['geopandas','shapely','pyproj','fiona','osgeo']:
 print(x, bool(importlib.util.find_spec(x)))
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg'); c=sqlite3.connect(f'file:{p}?mode=ro',uri=True)
print('metadata',c.execute('select srs_id,organization,organization_coordsys_id,definition from gpkg_spatial_ref_sys where srs_id=4326').fetchone()[:3])
print('county totals',c.execute('select state_code,count(*),count(distinct county_geoid),sum(county_geoid is null) from roads').fetchone())
print(c.execute('select state_code,county_geoid,count(*) from roads group by state_code,county_geoid order by county_geoid limit 10').fetchall())
print('null stats',c.execute('select sum(LINEARID is null or trim(LINEARID)=\'\'),sum(FULLNAME is null or trim(FULLNAME)=\'\'),sum(RTTYP is null or trim(RTTYP)=\'\'),sum(MTFCC is null or trim(MTFCC)=\'\') from roads').fetchone())