import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'results.csv',dtype={'GEOID':str})
for c in ['density_km_per_km2','density_unique_half_boundary_km_per_km2']:
 x=d[c]; q1,q3=x.quantile([.25,.75]); f=q3+1.5*(q3-q1)
 print(c,'median',x.median(),'fence',f,'count',int((x>f).sum()),'max',x.max())
print('high outlier aland max abs',d.loc[d.upper_outlier_1_5IQR,'area_vs_aland_pct'].abs().max())
print('top adjusted',d.iloc[0].density_unique_half_boundary_km_per_km2)
