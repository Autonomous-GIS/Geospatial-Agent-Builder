import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_WORKSPACE'],'hospital_road_context.csv'); d=pd.read_csv(p)
for col in ['road_length_km_1km','road_length_km_5km','road_density_km_per_km2_1km','road_density_km_per_km2_5km']:
 print(col,'median',d[col].median(),'min',d[col].min(),'max',d[col].max())
print('length ratio med', (d.road_length_km_5km/d.road_length_km_1km).median())
print('median paired density delta', (d.road_density_km_per_km2_5km-d.road_density_km_per_km2_1km).median())
