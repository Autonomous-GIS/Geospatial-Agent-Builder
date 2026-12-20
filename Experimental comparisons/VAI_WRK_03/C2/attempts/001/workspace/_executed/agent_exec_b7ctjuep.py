import os,json,pandas as pd
root=os.environ['AGENT_DATA_DIR']; g=json.load(open(root+'/counties.geojson')); print(g['features'][0]['properties'])
h=pd.read_csv(root+'/hospitals.csv'); pa=h[(h.state=='PA') & ((h.county.str.contains('Centre',case=False)) | (h.county_fips==42027))]
print('\nCandidates County/fips',len(pa)); print(pa[['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status']].to_string(index=False))
pop=pd.read_csv(root+'/county_population.csv'); print(pop[(pop.state_name=='Pennsylvania')&(pop.county_name.str.contains('Centre',case=False))].to_string(index=False))
print('geo centre')
for x in g['features']:
 if any('Centre' in str(v) for v in x['properties'].values()): print(x['properties'])