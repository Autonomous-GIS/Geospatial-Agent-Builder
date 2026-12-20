import pandas as pd,os,pathlib
x=pd.read_csv(pathlib.Path(os.environ['AGENT_WORKSPACE'])/'county_roads.csv')
print(x.loc[x.road_length_km.idxmin(),['county_name','road_length_km']].to_dict(),x.loc[x.road_length_km.idxmax(),['county_name','road_length_km']].to_dict())
print(x.loc[x.road_km_per_1000_population.idxmin(),['county_name','road_km_per_1000_population']].to_dict(),x.loc[x.road_km_per_1000_population.idxmax(),['county_name','road_km_per_1000_population']].to_dict())
print(x.road_length_km.sum())