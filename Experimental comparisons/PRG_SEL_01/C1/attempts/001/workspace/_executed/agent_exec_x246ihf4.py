import os,pandas as pd,json
ws=os.environ['AGENT_WORKSPACE']; df=pd.read_csv(os.path.join(ws,'tx_roads_by_county.csv')); prof=json.load(open(os.path.join(ws,'resource_profile.json')))
print(df.shape,df.columns.tolist())
print('rows',df.road_count.sum(),'unique ids',df.county_geoid.nunique(),'zero counties',int((df.road_count==0).sum()),'length km',df.mapped_road_length_km.sum())
print('count range',int(df.road_count.min()),int(df.road_count.max()))
for f in ['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']:
 print(f,int(df[f+'_nonempty_count'].sum()),round(df[f+'_completeness_pct'].min(),2),round(df[f+'_completeness_pct'].max(),2))
print(json.dumps(prof,indent=2))
print(df.head(3).to_string(index=False))