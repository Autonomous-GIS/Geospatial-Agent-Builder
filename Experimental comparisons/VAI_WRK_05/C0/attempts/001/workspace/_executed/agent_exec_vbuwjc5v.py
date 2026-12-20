import pandas as pd, os
f=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'); x=pd.read_csv(f); t=x[x.level=='tract']
for c,g in t.groupby('county'):
 print('\n',c,'n',len(g),'mean',g.nearest_open_hospital_km.mean(),'median',g.nearest_open_hospital_km.median(),'max',g.nearest_open_hospital_km.max(),'unweighted <=5,10',[(g.nearest_open_hospital_km<=k).mean()*100 for k in [5,10]])
 print(g.nlargest(8,'nearest_open_hospital_km')[['tract_geoid','tract_population_est','nearest_open_hospital_km']].to_string(index=False))
 print('low',g.nsmallest(3,'nearest_open_hospital_km')[['tract_geoid','nearest_open_hospital_km']].to_string(index=False))
print('\nsummary rows')
print(x[x.level=='county_summary'].to_string(index=False))