import os,pandas as pd,geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE']); c=pd.read_csv(p/'monitored_counties_2024.csv',dtype={'county_geoid':str}); g=gpd.read_file(p/'monitored_counties_2024.gpkg',layer='monitored_counties_2024')
print('rows/unique',len(c),c.county_geoid.nunique(),len(g),g.county_geoid.nunique())
print('same ordered IDs',c.county_geoid.tolist()==g.county_geoid.tolist())
print('ranks',c['rank'].tolist(),g['rank'].tolist())
print('rank monotonic values',bool(c.max_daily_mean_ug_m3_lc.is_monotonic_decreasing))
print('gpkg attrs match max',((c.max_daily_mean_ug_m3_lc.values-g.max_daily_mean_ug_m3_lc.values)**2<1e-12).all())
print('method exists', (p/'methods.md').exists(), 'all artifacts',[x.name for x in [p/'monitored_counties_2024.csv',p/'monitored_counties_2024.gpkg',p/'methods.md']])