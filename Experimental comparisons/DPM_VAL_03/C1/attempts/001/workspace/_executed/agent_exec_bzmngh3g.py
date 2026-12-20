import os,json,pandas as pd
p=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(p,'hospitals.csv'))
print('status',df.status.value_counts(dropna=False).to_dict())
sel=df[(df.state=='AZ')&(df.county=='Pima')&(df.status=='OPEN')]
print('selected',len(sel),'id unique',sel.hospital_id.nunique(),'missing coords',sel[['latitude','longitude']].isna().any(axis=1).sum(),'bounds',sel.longitude.min(),sel.longitude.max(),sel.latitude.min(),sel.latitude.max())
print('types',sel.type.value_counts(dropna=False).to_dict())
print('county codes',sel.county_fips.value_counts().to_dict()); print(sel[['hospital_id','name','latitude','longitude','type','status']].to_string(index=False))
gj=json.load(open(os.path.join(p,'counties.geojson'))); print('crs',gj.get('crs'))
for f in gj['features']:
 pr=f['properties']
 if pr.get('GEOID')=='04019' or pr.get('NAME')=='Pima': print('Pima',pr, f['geometry']['type'])