import os,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); s=json.load(open(w/'diagnostics.json'))
print('top geoms identifiers',d.iloc[:10][['GEOID','area_km2','area_vs_aland_pct','geometry_valid' if 'geometry_valid' in d else 'area_km2']].to_string(index=False))
# ranking area
for geoid in ['04013420213','04013422659','04013422624','04013420708','04013093101','04013619100']:
 r=d[d.GEOID==geoid].iloc[0]
 print(geoid,{k:r[k] for k in ['area_km2','road_length_m','density_km_per_km2','boundary_share_pct','exact_duplicate_reduction_pct','density_unique_half_boundary_km_per_km2','mtfcc_S1400_share_pct','area_vs_aland_pct']})
 x=r.area_km2
 print('area pct rank',100*(d.area_km2<=x).mean())
print('areas and density', 'median',d.area_km2.median(),'q5',d.area_km2.quantile(.05),'num less1',(d.area_km2<1).sum())
print('sums foreign',d.noncounty_tagged_length_m.sum(), 'max share',d.noncounty_tagged_share_pct.max(), 'n >0', (d.noncounty_tagged_length_m>.01).sum())
print('outlier boundary spans',d[d.upper_outlier_1_5IQR].boundary_share_pct.min(),d[d.upper_outlier_1_5IQR].boundary_share_pct.max())
print('top10 s1400 shares',d.mtfcc_S1400_share_pct.head(10).round(1).tolist())
