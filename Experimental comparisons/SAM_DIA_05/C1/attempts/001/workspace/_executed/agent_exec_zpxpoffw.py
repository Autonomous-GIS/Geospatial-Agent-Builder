import os,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); s=json.load(open(w/'diagnostics.json'))
print(d.iloc[0][['GEOID','NAME','area_vs_aland_pct','density_census_aland_km_per_km2']].to_dict())
print('top area distribution percentiles',d.area_km2.quantile([.01,.05,.5,.95,.99]).to_dict())
print('outlier geometry-aland discrepancies')
print(d[d.upper_outlier_1_5IQR][['GEOID','area_km2','aland_km2','area_vs_aland_pct']].to_string(index=False))
# calculate scenario fences
for c in ['density_half_boundary_km_per_km2','density_unique_geometry_km_per_km2']:
 x=d[c]; q1,q3=x.quantile([.25,.75]); print(c,'fence',q3+1.5*(q3-q1),'outliers',sum(x>q3+1.5*(q3-q1)))
