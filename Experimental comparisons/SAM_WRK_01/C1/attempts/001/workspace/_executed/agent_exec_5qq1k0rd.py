import os,pandas as pd,numpy as np
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tract_results.csv'); d=pd.read_csv(p)
print(d[d.poverty_rate_pct.isna()].to_string(index=False))
print(d[['poverty_rate_pct','developed_share_pct','raster_coverage_pct']].describe().to_string())
print('coverage below 100 count', (d.raster_coverage_pct<99.999).sum(),'sumvalid',d.raster_valid_area_km2.sum(),'sumtract',d.tract_area_km2.sum())
print('develop share range',d.developed_share_pct.min(),d.developed_share_pct.max())