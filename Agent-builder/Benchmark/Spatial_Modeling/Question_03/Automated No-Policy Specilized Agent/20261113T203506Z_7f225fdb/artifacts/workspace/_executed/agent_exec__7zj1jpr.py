import geopandas as gpd, os, numpy as np, pandas as pd
base=os.environ['AGENT_DATA_DIR']; m=gpd.read_file(os.path.join(base,'pm25_2024_eligible_monitors.gpkg')); grid=gpd.read_file(os.path.join(base,'pm25_screen_grid.gpkg'))
print('monitor n',len(m),'range',m.pm25_ug_m3.min(),m.pm25_ug_m3.max(),'mean',m.pm25_ug_m3.mean(),'median',m.pm25_ug_m3.median(),'std',m.pm25_ug_m3.std())
print('mon coords bounds',m.total_bounds,'grid bounds',grid.total_bounds)
print('monitor quantiles',m.pm25_ug_m3.quantile([0,.1,.25,.5,.75,.9,1]).to_dict())
print('grid first/all coords')
print(grid[['location_id']].assign(x=grid.geometry.x,y=grid.geometry.y).to_string(index=False))