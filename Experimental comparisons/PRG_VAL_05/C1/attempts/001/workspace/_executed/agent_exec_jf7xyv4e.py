import pandas as pd, os
from pathlib import Path
r=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'results.csv')
print('pct outside',392.2825668091178/276675.3823107986*100)
print('largest increase spatial minus attributed')
print(r.nlargest(3,'difference_km')[['county','difference_km','difference_pct_of_source']].to_string(index=False))
print('largest decrease')
print(r.nsmallest(3,'difference_km')[['county','difference_km','difference_pct_of_source']].to_string(index=False))
print('csv totals',r.spatial_road_km.sum(),r.source_attributed_full_feature_km.sum(),r.difference_km.sum())