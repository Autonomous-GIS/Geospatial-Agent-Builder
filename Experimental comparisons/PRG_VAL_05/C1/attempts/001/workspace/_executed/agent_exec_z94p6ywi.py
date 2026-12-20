import pandas as pd, json, os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(w/'results.csv')
print(r.to_string(index=False,formatters={c:(lambda x:f'{x:,.3f}') for c in ['spatial_road_km','source_attributed_full_feature_km','difference_km','difference_pct_of_source']}))
print('\npositive difference ranking')
print(r.sort_values('difference_km').head(8)[['county','county_geoid','spatial_road_km','source_attributed_full_feature_km','difference_km','difference_pct_of_source']].to_string(index=False))
print('max abs',r.loc[r.difference_km.abs().idxmax()].to_dict())
