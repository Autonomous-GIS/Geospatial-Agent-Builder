import pandas as pd,json,os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv');
print(h[(h.state=='PA') & (h.county.str.contains('Centre',case=False,na=False))].to_string(index=False))
g=json.load(open(D+'/counties.geojson'))
for x in g['features']:
 p=x['properties']
 if 'Centre' in str(p): print(p)
print('pop',pd.read_csv(D+'/county_population.csv').query('state_fips==42 and county_fips==27').to_dict('records'))