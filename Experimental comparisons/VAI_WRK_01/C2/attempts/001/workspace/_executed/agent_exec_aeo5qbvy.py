import os,pathlib,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'travis_health_geography.csv')
print('acute distance',d.nearest_hospital_distance_miles_geodesic.shape)
print('alt closer acute',int((d.nearest_open_any_hospital_distance_miles_geodesic < d.nearest_hospital_distance_miles_geodesic-1e-6).sum()))
print('alt provider differs count based dist?')
print('assess 5.5 line?',open(w/'assessment.md').read().splitlines()[4])
