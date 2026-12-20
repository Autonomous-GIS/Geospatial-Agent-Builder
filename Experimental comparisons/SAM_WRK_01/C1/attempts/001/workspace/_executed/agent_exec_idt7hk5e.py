import os,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tract_results.csv');d=pd.read_csv(p)
print(d.raster_coverage_pct.min(),d.raster_coverage_pct.median(),d.raster_coverage_pct.max(),d.raster_coverage_pct.mean(),d.raster_coverage_pct.describe().to_dict())
