import os,pathlib,sqlite3,json,pandas as pd,geopandas as gpd,re
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
# inspect local metadata tables (not infer provenance)
con=sqlite3.connect(r/'tracts_az.gpkg'); tabs=pd.read_sql("select name from sqlite_master where type='table'",con).name.tolist(); print('gpkg tables',tabs)
for t in ['gpkg_contents','gpkg_geometry_columns','gpkg_metadata_reference','gpkg_metadata']:
 if t in tabs:
  try: print(t, pd.read_sql(f'SELECT * FROM {t} LIMIT 5',con).to_dict('records'))
  except Exception as e: print(t,str(e))
con.close()
# final artifact checks
out=pd.read_csv(w/'results.csv',dtype='string')
print('rows cols',out.shape,'leading geoids',out.GEOID.str.len().value_counts().to_dict(), 'null geoids',out.GEOID.isna().sum(),'dups',out.GEOID.duplicated().sum())
print('statuses',out.join_status.value_counts().to_dict())
print('all identifier flags', {c:out[c].value_counts(dropna=False).to_dict() for c in ['geo_components_geoid_match','geo_full_qualified_match','acs_components_geoid_match','geo_full_code_match','acs_tract_label_match','acs_county_label_match']})
print('WKT starts',out.geometry_wkt.str.split(' ').str[0].value_counts().to_dict(),'WKT null',out.geometry_wkt.isna().sum())
print('est values numeric check', {c:int(pd.to_numeric(out[c],errors='coerce').notna().sum()) for c in ['acs_total_population_est','acs_median_household_income_usd_est','acs_poverty_universe_est','acs_below_poverty_est']})
print('note wordcount',len(re.findall(r"\b[\w-]+\b",(w/'decision_note.md').read_text())))
print('summary',json.loads((w/'audit_summary.json').read_text()))