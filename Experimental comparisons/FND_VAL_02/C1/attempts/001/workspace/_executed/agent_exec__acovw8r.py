import pandas as pd, os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'road_boundary_audit.csv'); d=pd.read_csv(p,nrows=10)
print(d[['county_geoid','mapped_county_geoids']].to_string(index=False)); print(d.mapped_county_geoids.str.count(r'\|').sum())