import os,pathlib,sqlite3,pandas as pd,json,hashlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
# Verify CSV field states without pandas NA-token conversion.
raw=pd.read_csv(root/'acs_fl.csv',dtype='string',keep_default_na=False,na_filter=False)
c='median_household_income_usd_est'
print('raw median-income empty',int(raw[c].eq('').sum()),'whitespace-only',int(raw[c].str.strip().eq('').sum()),'literal tokens',raw[c].str.upper().value_counts().loc[lambda x:x.index.isin(['NA','N/A','NULL','-888888888',''])].to_dict())
print('raw duplicate key rows',int(raw.GEOID.duplicated(keep=False).sum()),'raw components mismatch',int((raw.GEOID!=raw.state+raw.county+raw.tract).sum()))
# Inspect GeoPackage metadata tables and contents.
con=sqlite3.connect(root/'tracts_fl.gpkg'); tables=pd.read_sql_query("select name from sqlite_master where type='table' order by name",con)['name'].tolist()
print('gpkg tables',tables)
for t in ['gpkg_contents','gpkg_spatial_ref_sys','gpkg_metadata','gpkg_metadata_reference']:
 if t in tables:
  df=pd.read_sql_query('select * from "'+t+'" limit 8',con)
  print(t,df.to_dict('records'))
con.close()
# Verify existing deliverables parse, paths and key claims directly from them.
r=pd.read_csv(ws/'acs_integrity_report.csv',dtype='string',keep_default_na=False)
s=json.loads((ws/'audit_summary.json').read_text())
print('report rows',len(r),'status counts',r.status.value_counts().to_dict(),'files',[p.name for p in [ws/'acs_integrity_report.csv',ws/'audit_summary.json']])