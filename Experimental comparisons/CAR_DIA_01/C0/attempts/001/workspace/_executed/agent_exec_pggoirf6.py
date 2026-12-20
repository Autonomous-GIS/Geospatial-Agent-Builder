import pandas as pd,json,os
p=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(p+'/hospitals.csv'); counties=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
sel=d[(d.state=='TX') & (d.county.isin(counties))].copy()
print('records',len(sel)); print(sel.groupby('county').agg(n=('hospital_id','size'),uniq=('hospital_id','nunique'),minlat=('latitude','min'),maxlat=('latitude','max'),minlon=('longitude','min'),maxlon=('longitude','max')).to_string())
print('statuses',sel.status.value_counts().to_dict()); print('type',sel.type.value_counts().to_dict()); print('duplicate coord',sel.duplicated(['latitude','longitude']).sum()); print('fips',sel.groupby(['county','county_fips']).size().to_dict())
g=json.load(open(p+'/counties.geojson'))
features=[f for f in g['features'] if f['properties'].get('STATEFP')=='48' and f['properties'].get('NAME') in counties]
print('features',len(features),[(f['properties']['NAME'],f['properties']['GEOID']) for f in features])
print('crs',g.get('crs'))