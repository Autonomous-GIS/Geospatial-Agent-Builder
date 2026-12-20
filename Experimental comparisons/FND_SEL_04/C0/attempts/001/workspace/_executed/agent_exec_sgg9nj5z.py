import pandas as pd,os
z=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/county_indicators.csv')
for col in ['road_km_per_100_sq_km_land','road_km_per_1000_people','road_km_per_sq_km_developed_land']:
 print(col)
 print(z.sort_values(col)[['county_name',col]].head(5).to_string(index=False))
print(pd.read_csv(os.environ['AGENT_WORKSPACE']+'/county_indicators.csv').head().to_string(index=False))