import geopandas as gpd,pandas as pd,os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']);w=Path(os.environ['AGENT_WORKSPACE'])
x=gpd.read_file(w/'clusters.gpkg').to_crs(26912)
for cid,z in x.groupby('cluster_id'):
 rows=list(z.iterrows()); print(cid)
 for i in range(len(rows)):
  for j in range(i+1,len(rows)):
   a=rows[i][1].geometry;b2=rows[j][1].geometry
   print(rows[i][1].GEOID,rows[j][1].GEOID,'touch',a.touches(b2),'shared boundary m',a.boundary.intersection(b2.boundary).length)
# total summary
s=pd.read_csv(w/'cluster_summary.csv'); print('aggregate populations',s.estimated_total_population.sum(),'poverty',s.estimated_below_poverty.sum(),'poverty denominator',s.poverty_universe_est.sum(),'rate',s.estimated_below_poverty.sum()/s.poverty_universe_est.sum())