import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'),dtype={'tract_geoid':str}); t=x[x.level=='tract']
for c,g in t.groupby('county'):
 print(c,g.nlargest(4,'nearest_open_hospital_km')[['tract_geoid','tract_population_est','nearest_open_hospital_km']].to_string(index=False))