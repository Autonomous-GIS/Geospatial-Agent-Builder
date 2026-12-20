import pandas as pd, pathlib, os, numpy as np
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'tract_road_values.csv'; d=pd.read_csv(p,dtype={'GEOID':str})
print(pd.crosstab(d.density_quintile,d.total_length_quintile))
print('rows totalQ5',d[d.total_length_quintile==5][['GEOID','road_length_km','road_length_km_per_land_km2','density_quintile']].sort_values('road_length_km').to_string(index=False))
print('densityQ5',d[d.density_quintile==5][['GEOID','road_length_km','road_length_km_per_land_km2','total_length_quintile']].to_string(index=False))
print('recompute bins',pd.qcut(d.road_length_km_per_land_km2,q=5,labels=False).value_counts().sort_index().to_dict(), pd.qcut(d.road_length_km,q=5,labels=False).value_counts().sort_index().to_dict())