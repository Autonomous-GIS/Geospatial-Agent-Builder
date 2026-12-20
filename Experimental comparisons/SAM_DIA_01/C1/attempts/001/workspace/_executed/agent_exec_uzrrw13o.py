from pathlib import Path
import os, geopandas as gpd, pandas as pd, numpy as np
W=Path(os.environ['AGENT_WORKSPACE']); f=W/'tract_road_method_comparison.csv'
df=pd.read_csv(f)
print(df.shape,df.columns.tolist())
print(df[['road_km_fractional_clipped','road_km_midpoint_assignment','road_km_max_overlap_assignment']].sum().round(4).to_dict())
print('missing',df.isna().sum().to_dict(),'duplicate tract',df.tract_geoid.duplicated().sum(),'all positive', (df.road_km_fractional_clipped>0).all())
