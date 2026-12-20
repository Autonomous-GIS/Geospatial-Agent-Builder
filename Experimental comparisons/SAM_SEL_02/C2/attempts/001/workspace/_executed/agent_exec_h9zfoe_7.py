import pandas as pd,os
from pathlib import Path
d=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'tract_roads_population.csv',dtype={'GEOID':str})
for label, q in [('lowest density',d.nsmallest(3,'population_density_per_km2')),('largest area',d.nlargest(3,'land_area_km2')),('smallest area',d.nsmallest(3,'land_area_km2')),('lowest roads',d.nsmallest(3,'road_concentration_km_per_km2'))]:
 print('\n'+label)
 print(q[['GEOID','NAMELSAD','total_population_est','land_area_km2','population_density_per_km2','road_length_km','road_concentration_km_per_km2']].to_string(index=False))