import pandas as pd,json,os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); s=json.load(open(w/'diagnostics.json'))
print('top summary',s['top'][:10])
for c in ['density_km_per_km2','density_half_boundary_km_per_km2','density_unique_geometry_km_per_km2','density_unique_half_boundary_km_per_km2','density_census_aland_km_per_km2']:
 x=d[c]; q1,q3=x.quantile([.25,.75]); print(c,'median',x.median(),'p99',x.quantile(.99),'max',x.max(),'fence',q3+1.5*(q3-q1),'fence n',sum(x>q3+1.5*(q3-q1)),'raw fence n',sum(x>s['iqr_fence']))
print('outlier areas q5, median',d.area_km2.quantile(.05),d.area_km2.median())
print('CSV columns',d.columns.tolist())
print('GEOID first',d.GEOID.head().tolist())
