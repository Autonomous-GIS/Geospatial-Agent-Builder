import pandas as pd, os, pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(p/'travis_health_geography.csv')
print(d.nlargest(5,'nearest_hospital_distance_miles_geodesic')[['GEOID','nearest_hospital_distance_miles_geodesic','population_est','population_density_per_sq_km_est','nearest_hospital_county']].to_string(index=False))
print('nearest IDs unique?',d.nearest_open_acute_hospital_id.nunique(),'tract unique',d.GEOID.nunique(),'rows',len(d))
print(d.nsmallest(1,'nearest_hospital_distance_miles_geodesic')[['GEOID','nearest_hospital_distance_miles_geodesic','population_density_per_sq_km_est']].to_string(index=False))