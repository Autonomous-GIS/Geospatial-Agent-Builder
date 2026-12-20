import os,pandas as pd,sqlite3
base=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(os.path.join(base,'acs_az.csv'),dtype={'GEOID':str,'state':str,'county':str})
c=pd.read_csv(os.path.join(base,'county_population.csv'),dtype={'GEOID':str})
con=sqlite3.connect(os.path.join(base,'tracts_az.gpkg'))
g=pd.read_sql_query('select GEOID, STATEFP, COUNTYFP from tracts',con,dtype=str)
sub=a[(a.state=='04')&(a.county=='013')].copy()
geom=g[(g.STATEFP=='04')&(g.COUNTYFP=='013')]
county=c[c.GEOID=='04013'].iloc[0]
tract_sum=pd.to_numeric(sub.total_population_est).sum()
est=int(county.population_2024)
diff=tract_sum-est
print('acs county rows',len(sub),'unique',sub.GEOID.nunique(),'missing',sub.total_population_est.isna().sum(),'sum',tract_sum,'zero',sum(pd.to_numeric(sub.total_population_est)==0))
print('geometry',len(geom),'unique',geom.GEOID.nunique(),'acs-only',len(set(sub.GEOID)-set(geom.GEOID)),'geometry-only',len(set(geom.GEOID)-set(sub.GEOID)))
print('estimate',est,'difference',diff,'pct estimate',diff/est*100,'tract-to-est',tract_sum/est*100,'relative tract total',diff/tract_sum*100)
print('county duplicate records',sum(c.GEOID=='04013'))
print('acs statecounty mismatches GEOID',sum(sub.GEOID.str[:5]!='04013'))
print('value dtype/summary',pd.to_numeric(sub.total_population_est).describe().to_dict())