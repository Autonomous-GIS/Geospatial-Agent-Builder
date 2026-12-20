import os,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'results.csv',dtype={'GEOID':str});s=json.load(open(w/'diagnostics.json'))
for c in ['density_km_per_km2','density_half_boundary_km_per_km2','density_unique_geometry_km_per_km2','density_unique_half_boundary_km_per_km2']:
 x=d[c]; a,b=x.quantile([.25,.75]); print(c,'max',x.max(),'median',x.median(),'fence',b+1.5*(b-a),'outlier ct',int((x>b+1.5*(b-a)).sum()))
print('top1',d.iloc[0][['GEOID','density_km_per_km2','density_unique_geometry_km_per_km2','density_unique_half_boundary_km_per_km2','exact_duplicate_reduction_pct','boundary_share_pct','mtfcc_S1400_share_pct']].to_dict())
print('combined top rows',d[['GEOID','density_unique_half_boundary_km_per_km2']].head(5).to_dict('records'))
print('dupes',s['n_duplicate_geom_features'],s['n_duplicate_geom_groups'],s['total_length_m'],s['total_length_unique_geometry_m'])
