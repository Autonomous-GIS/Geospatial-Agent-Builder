import pandas as pd, json, os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); pop=pd.read_csv(D+'/county_population.csv',dtype={'GEOID':str}); geo=json.load(open(D+'/counties.geojson'))
print(h.state.value_counts().head(20).to_string()); print('Texas rows',sum(h.state=='TX')); tx=h[h.state=='TX']; print(tx.status.value_counts(dropna=False).to_dict());print(tx.type.value_counts().head(12).to_dict());print('coords bounds', tx.longitude.min(),tx.longitude.max(),tx.latitude.min(),tx.latitude.max())
print('county_pop states',pop.state_name.value_counts().to_dict()); print('TX counties',sum(pop.state_name=='Texas'))
features=[x for x in geo['features'] if x['properties'].get('STATEFP')=='48'];print('Texas geo',len(features));print(features[0]['properties'] if features else 'none')
print('TX county values examples', tx[['county','county_fips']].drop_duplicates().head(10).to_string(index=False))