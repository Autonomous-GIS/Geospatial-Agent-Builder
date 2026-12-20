import os,pandas as pd,json
root=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(root+'/hospitals.csv');
pa=h[h.state.eq('PA')]; print('PA rows',len(pa)); print(pa[['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status','source']].to_string(index=False))
pop=pd.read_csv(root+'/county_population.csv'); print('\nCentre pop',pop[(pop.state_name=='Pennsylvania')&(pop.county_name.str.contains('Centre',case=False))].to_string(index=False))
g=json.load(open(root+'/counties.geojson')); print('features',len(g['features'])); f=[x for x in g['features'] if str(x['properties']).find('Centre')>=0]; print('matches',len(f)); print(f[:2])