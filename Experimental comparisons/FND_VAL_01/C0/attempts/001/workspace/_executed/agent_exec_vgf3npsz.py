import os,pandas as pd,sqlite3
base=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(base,'acs_az.csv'),dtype=str); c=pd.read_csv(os.path.join(base,'county_population.csv'),dtype=str)
print(a[a.county=='013'][['GEOID','NAME','total_population_est']].head(3).to_string(index=False))
print(a[a.county=='013'].tail(3)[['GEOID','NAME','total_population_est']].to_string(index=False))
print(a[a.county=='013'].total_population_est.astype(float).sum())
print(c[c.GEOID=='04013'].to_string(index=False))
con=sqlite3.connect(os.path.join(base,'tracts_az.gpkg'))
g=pd.read_sql('select GEOID from tracts',con,dtype=str)
sub=a[a.county=='013']
print(len(sub),len(set(sub.GEOID)&set(g.GEOID)),set(sub.GEOID)-set(g.GEOID),set(g.GEOID)-set(sub.GEOID))
print('missing acs?',a.total_population_est.isna().sum())
