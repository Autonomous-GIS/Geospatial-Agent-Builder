import pandas as pd, json, os
D=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(D+'/hospitals.csv')
pa=df[df.state.eq('PA')]
print('PA rows',len(pa))
print(pa.to_string(index=False))
g=json.load(open(D+'/counties.geojson')); print('geo keys',g.keys(),len(g.get('features',[]))); print(g['features'][0].keys()); print(g['features'][0]['properties'])
pop=pd.read_csv(D+'/county_population.csv'); print(pop[(pop.state_fips==42)&(pop.county_fips==27)].to_string(index=False))