import pandas as pd,os
w=os.environ['AGENT_WORKSPACE'];d=pd.read_csv(w+'/map_data.csv');
print(d.sort_values('mapped_road_km').head(5)[['NAME','mapped_road_km','road_km_per_1000_residents']].to_string(index=False))
print(d.sort_values('mapped_road_km',ascending=False).head(5)[['NAME','mapped_road_km','road_km_per_1000_residents']].to_string(index=False))
print(d.sort_values('road_km_per_1000_residents').head(8)[['NAME','road_km_per_1000_residents']].to_string(index=False))
print(d.sort_values('road_km_per_1000_residents',ascending=False).head(8)[['NAME','road_km_per_1000_residents']].to_string(index=False))
print(d.sort_values('road_km_per_km2_land').head(5)[['NAME','road_km_per_km2_land']].to_string(index=False))
print(d.columns.tolist(),d.isna().sum().sum())