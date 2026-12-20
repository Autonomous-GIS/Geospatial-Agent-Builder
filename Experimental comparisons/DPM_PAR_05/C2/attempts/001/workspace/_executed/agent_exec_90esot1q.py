import os,pathlib,pandas as pd,geopandas as gpd,numpy as np,json
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
s=pd.read_csv(r/'hospitals.csv',dtype={'hospital_id':'string','county_fips':'string'}); s.insert(0,'source_row',np.arange(1,len(s)+1))
e=s[(s.state=='WA')&(s.county.str.casefold()=='king')&(s.county_fips=='53033')&(s.status=='OPEN')].reset_index(drop=True)
g=gpd.read_file(w/'facilities.gpkg',layer='open_records',dtype={'hospital_id':'string','county_fips':'string'})
orig=['hospital_id','name','state','county','county_fips','latitude','longitude','beds','type','status','staff','trauma','helipad','source']
print('row source sequence same',g.source_row.tolist()==e.source_row.tolist())
print('id exact same',g.hospital_id.astype(str).tolist()==e.hospital_id.astype(str).tolist())
print('original attrs exact',all(g[c].fillna('__NULL__').astype(str).tolist()==e[c].fillna('__NULL__').astype(str).tolist() for c in orig))
print('audit rows',len(pd.read_csv(w/'audit.csv')),'schema',pd.read_csv(w/'audit.csv').columns.tolist())
print('note words',len((w/'decision_note.md').read_text().split()))
print('gpkg layers',gpd.list_layers(w/'facilities.gpkg').to_dict('records'))