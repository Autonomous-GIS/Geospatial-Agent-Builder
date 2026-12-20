import pandas as pd,os,pathlib,numpy as np
c=pd.read_csv(pathlib.Path(os.environ['AGENT_WORKSPACE'])/'travis_health_geography.csv')
print('CSV alt avg',np.average(c.nearest_open_any_hospital_distance_miles_geodesic,weights=c.population_est),'median',np.median(c.nearest_open_any_hospital_distance_miles_geodesic),'max',c.nearest_open_any_hospital_distance_miles_geodesic.max())
print(c[['nearest_hospital_distance_miles_geodesic','nearest_open_any_hospital_distance_miles_geodesic']].head().to_string(index=False))