import os,pandas as pd
r=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'),dtype={'GEOID':str})
print('zero pop',sum(r.total_population_est==0),'near no beds',sum((r.open_hospitals_10km>0)&(r.facilities_with_beds_10km==0)),'zero pop nearby/no beds',r[(r.total_population_est==0)&(r.open_hospitals_10km>0)][['GEOID','open_hospitals_10km','facilities_with_beds_10km','facilities_missing_beds_10km']].to_dict('records'))
print('beds missing open WA, King')
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')); wa=h[(h.state=='WA')&(h.status=='OPEN')]; print(len(wa),wa.beds.isna().sum()); kk=wa[wa.county_fips==53033]; print(len(kk),kk.beds.isna().sum())