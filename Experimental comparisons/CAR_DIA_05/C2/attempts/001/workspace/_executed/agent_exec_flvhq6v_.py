import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']);d=pd.read_csv(w/'map_data.csv')
print(d[d.NAME.isin(['Island','King','Clark','Pierce','Snohomish','Spokane','Garfield','Columbia','Jefferson'])][['NAME','raw_mapped_feature_km','exact_geometry_unique_km','duplicate_excess_pct','unique_km_per_1000_population','unique_km_per_100_land_km2','raw_total_rank_low_to_high','unique_per_capita_rank_low_to_high']].round(3).to_string(index=False))
print('duplicate total',d.duplicate_feature_excess_km.sum(),d.raw_mapped_feature_km.sum(),100*d.duplicate_feature_excess_km.sum()/d.raw_mapped_feature_km.sum())
