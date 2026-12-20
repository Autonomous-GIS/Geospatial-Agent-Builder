import os,pandas as pd
x=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/results.csv',dtype={'geoid':str}); t=x[x.record_type=='tract'].copy(); t['county']=t.geoid.str[:5]; t['same_county']=t.nearest_hospital_county.str.casefold().map({'king':'53033','pierce':'53053'}).eq(t.county)
print('nearest county outside tract county n',(~t.same_county).sum(),'/',len(t)); print(t.loc[~t.same_county].groupby(['county','nearest_hospital_county']).size().to_dict());
for geoid in ['53033','53053']:
 y=t[t.county==geoid]; print(geoid,'cross near count',(~y.same_county).sum(),'population',y.loc[~y.same_county,'tract_population_sum_est'].sum(),'distance bounds', y.nearest_open_hospital_km.min(),y.nearest_open_hospital_km.max())
print('all distances quantiles',t.groupby('county').nearest_open_hospital_km.quantile([.1,.25,.5,.75,.9]).unstack().round(2).to_dict())
