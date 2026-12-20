import os,pandas as pd,json
from shapely.geometry import shape,Point
root=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(root+'/hospitals.csv'); g=json.load(open(root+'/counties.geojson'))
print('dup hospital ids',h.hospital_id.duplicated().sum(),'duplicate rows ids list',h[h.hospital_id.duplicated(False)].hospital_id.value_counts().head(10).to_dict())
print('negative beds',int((h.beds<0).sum()),'open missing beds',int((h.status=='OPEN').mul(h.beds.isna()).sum()),'open count',int((h.status=='OPEN').sum()))
print('PA open/missing/negative',len(h[(h.state=='PA')&(h.status=='OPEN')]),h[(h.state=='PA')&(h.status=='OPEN')].beds.isna().sum(), (h[(h.state=='PA')&(h.status=='OPEN')].beds<0).sum())
ft=[x for x in g['features'] if x['properties']['STATEFP']=='42']
print('PA polygons',len(ft),'invalid',sum(not shape(x['geometry']).is_valid for x in ft))
# boundaries and spatial join memberships for pa points
pa=h[h.state=='PA']; multi=[]; none=[]
for _,r in pa.iterrows():
 pt=Point(r.longitude,r.latitude); matches=[x['properties']['GEOID'] for x in ft if shape(x['geometry']).covers(pt)]
 if len(matches)!=1: multi.append((r.hospital_id,matches))
print('PA not exactly one covers',multi)
print('source counties fips valid?', sorted(set(pa.county_fips)-set(int(x['properties']['GEOID']) for x in ft)))
print('PA centers candidates details',pa[(pa.county_fips==42027)][['hospital_id','beds','status','type']].to_dict('records'))