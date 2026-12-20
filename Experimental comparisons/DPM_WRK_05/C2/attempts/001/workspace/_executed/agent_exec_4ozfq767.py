import geopandas as gpd,pandas as pd, pathlib,os, sqlite3, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); road=D/'roads_wa.gpkg'
con=sqlite3.connect(road)
print('gpkg contents',pd.read_sql('select table_name,data_type,srs_id from gpkg_contents',con).to_dict('records'))
print('metadata tables',[r[0] for r in con.execute("select name from sqlite_master where type='table'") if 'metadata' in r[0]])
r=gpd.read_file(road,rows=6);print(r.drop(columns='geometry').to_string(index=False));print('geom',r.geometry.geom_type.value_counts().to_dict())
# aggregate properties using SQL
for col in ['LINEARID','RTTYP','MTFCC','state_code','county_geoid']:
 print(col, pd.read_sql(f'SELECT "{col}", count(*) n FROM roads GROUP BY "{col}" ORDER BY n DESC LIMIT 12',con).to_dict('records'))
print('dups lineid',pd.read_sql('select count(*) n, count(distinct LINEARID) nd, sum(case when LINEARID is null or LINEARID="" then 1 else 0 end) blank from roads',con))
print('county cross state codes',pd.read_sql('select state_code,count(*) n from roads group by state_code',con).to_dict('records'))
