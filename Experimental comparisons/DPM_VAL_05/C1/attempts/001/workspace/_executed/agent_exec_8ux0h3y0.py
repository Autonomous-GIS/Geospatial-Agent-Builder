import geopandas as gpd,os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE']);g=gpd.read_file(p/'validated_tracts.gpkg')
e=g[~g.usable_both.astype(bool)].copy(); c=e.to_crs(4326).geometry.centroid
print(e.assign(lon=c.x,lat=c.y)[['GEOID','NAME_geo','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est','ALAND','lon','lat','exclusion_reason']].to_string(index=False))