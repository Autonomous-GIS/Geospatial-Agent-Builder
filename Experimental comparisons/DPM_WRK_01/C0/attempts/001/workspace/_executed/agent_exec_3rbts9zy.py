import pandas as pd, json, os, importlib.util
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv',dtype={'county_fips':str}); tx=h[h.state.eq('TX')]
for c in ['beds','staff']:
 print(c, 'non-null',tx[c].notna().sum(),'sum',tx[c].sum(),'range',tx[c].min(),tx[c].max())
print('geo libs', [(x,bool(importlib.util.find_spec(x))) for x in ['geopandas','fiona','shapely','pyogrio']])
pop=pd.read_csv(p+'/county_population.csv',dtype={'GEOID':str}); geo=json.load(open(p+'/counties.geojson'))
print('pop TX',len(pop[pop.state_fips.astype(str).str.zfill(2)=='48']),pop[pop.state_fips.astype(str).str.zfill(2)=='48'].head(2).to_dict('records'))
gtx=[f for f in geo['features'] if f['properties']['STATEFP']=='48']; print('geo tx',len(gtx),gtx[0]['properties'])