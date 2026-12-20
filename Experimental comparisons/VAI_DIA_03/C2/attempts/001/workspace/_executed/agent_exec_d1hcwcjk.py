import os, pathlib, sqlite3, json, geopandas as gpd, pandas as pd, numpy as np
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
con=sqlite3.connect(root/'tracts_fl.gpkg')
tables=[r[0] for r in con.execute("select name from sqlite_master where type='table'")]
print('gpkg tables',tables)
for tbl in ['gpkg_contents','gpkg_metadata','gpkg_metadata_reference']:
 if tbl in tables:
  try: print(tbl,con.execute(f'SELECT * FROM {tbl}').fetchmany(4))
  except Exception as e: print(tbl,e)
con.close()
print('geojson header', (root/'counties.geojson').read_text()[:500])
# output validation
out=pd.read_csv(ws/'boundary_diagnosis.csv')
s=out[out.record_type=='summary'].set_index('diagnostic')
t=out[out.record_type=='tract']
print('output',len(out),len(t),t.GEOID.nunique(),out.isna().sum().to_dict())
print('tract statuses',t.diagnostic.value_counts().to_dict())
print('source current counts CRS etc',gpd.read_file(root/'counties.geojson').crs,gpd.read_file(root/'tracts_fl.gpkg').crs)
print('area identity county',s.loc['intersection_all_tracts_and_county','value']+s.loc['county_uncovered_by_tract_union','value'],s.loc['county_geometry_area','value'])
print('tract area identity',s.loc['intersection_all_tracts_and_county','value']+s.loc['all_tract_union_outside_county','value'],s.loc['tract_union_area_all','value'])