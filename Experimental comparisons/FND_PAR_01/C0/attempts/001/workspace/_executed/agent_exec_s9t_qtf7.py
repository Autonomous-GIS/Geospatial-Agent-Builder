import os, sqlite3, pandas as pd, json
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv');
print(h[(h.state=='TX') & (h.county.str.upper()=='TRAVIS')][['hospital_id','name','county_fips','latitude','longitude','status']].to_string(index=False));
con=sqlite3.connect(D+'/roads_tx.gpkg');
print(con.execute('pragma table_info(roads)').fetchall()); print('cnt',con.execute('select count(*) from roads').fetchone());
print(con.execute('select * from gpkg_contents').fetchall());
with open(D+'/counties.geojson') as f: x=json.load(f)
print(x['features'][0]['properties']); print('features',len(x['features']))