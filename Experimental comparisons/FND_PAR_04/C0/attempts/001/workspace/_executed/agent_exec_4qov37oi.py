import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'road_development_sensitivity.csv'))
for metric in ['road_km_per_developed_km2','median_grid_road_km_per_developed_km2','road_density_km_per_100km2']:
 print(metric)
 for s in ['county','10km_grid','2km_grid']:
  z=x[x.scale==s].set_index('county')[metric]
  print(s, z.to_dict(), 'ratio C/M',z['Coconino']/z['Maricopa'])
