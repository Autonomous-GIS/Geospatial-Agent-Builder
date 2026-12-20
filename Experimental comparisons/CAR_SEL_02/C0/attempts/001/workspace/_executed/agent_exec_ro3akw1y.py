import os,pandas as pd,json
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); p=pd.read_csv(D+'/county_population.csv');
tx=h[h.state.eq('TX')].copy(); tx['fips']=tx.county_fips.astype(int).astype(str).str.zfill(5)
counts=tx.groupby('fips').size()
p=p[p.state_fips.eq(48)].copy(); p['fips']=p.GEOID.astype(str).str.zfill(5)
x=p.merge(counts.rename('hospital_count'),left_on='fips',right_index=True,how='left'); x.hospital_count=x.hospital_count.fillna(0).astype(int); x['per_100k']=x.hospital_count/x.population_2024*100000
print('total',len(tx),'county count',len(x),'zero',sum(x.hospital_count==0),'rate quantiles',x.per_100k.quantile([0,.25,.5,.75,.9,.95,1]).to_dict())
print('top',x.sort_values('per_100k',ascending=False)[['county_name','hospital_count','population_2024','per_100k']].head(10).to_string(index=False))
# geometry coverage
j=json.load(open(D+'/counties.geojson')); feats=[f for f in j['features'] if str(f['properties']['GEOID']).zfill(5).startswith('48')]; print('geo tx',len(feats), feats[0]['properties']['GEOID'])