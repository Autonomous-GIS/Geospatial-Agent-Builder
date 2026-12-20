import os,json
import pandas as pd, numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(w/'results.csv')
s=json.load(open(w/'diagnostics.json'))
print('max |area difference| pct',df.area_vs_aland_pct.abs().max(),df.loc[df.area_vs_aland_pct.abs().idxmax(),['GEOID','area_vs_aland_pct','area_km2','aland_km2']].to_dict())
print('outlier rows')
print(df.loc[df.upper_outlier_1_5IQR,['GEOID','area_km2','road_length_m','density_km_per_km2','boundary_share_pct','exact_duplicate_reduction_pct','density_half_boundary_km_per_km2','density_unique_geometry_km_per_km2']].to_string(index=False))
for col in ['density_km_per_km2','density_half_boundary_km_per_km2','density_unique_geometry_km_per_km2','density_census_aland_km_per_km2']:
 print(col,'max',df[col].max(),'median',df[col].median(),'p99',df[col].quantile(.99),'above base fence',int((df[col]>s['iqr_fence']).sum()),'top rank raw top',df[col].idxmax())
# Source tags contribution max
print('noncounty top')
print(df.nlargest(10,'noncounty_tagged_share_pct')[['GEOID','noncounty_tagged_length_m','noncounty_tagged_share_pct','density_km_per_km2']].to_string(index=False))
print('top 1 with comparator same-area ±25%')
t=df.iloc[0]; sub=df[(df.area_km2>=t.area_km2*.75)&(df.area_km2<=t.area_km2*1.25)]
print(t.GEOID,'area',t.area_km2,'same area n',len(sub),'density median',sub.density_km_per_km2.median(),'q90',sub.density_km_per_km2.quantile(.9),'max',sub.density_km_per_km2.max())
# check fields
print('top tracts all raw list count',len(df.head(20)))