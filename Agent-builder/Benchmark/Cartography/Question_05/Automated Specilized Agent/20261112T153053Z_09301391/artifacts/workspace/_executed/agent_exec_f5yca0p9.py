import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'park_property_area_nta.gpkg'); d=gpd.read_file(D/'park_space_draft_map.gpkg')
print('unique IDs/name',g.nta2020.nunique(),g.ntaname.nunique(),'null',g[['nta2020','ntaname','boroname','park_property_m2','park_property_fraction']].isna().sum().to_dict())
print('negative', (g[['park_property_m2','park_property_fraction']]<0).sum().to_dict(),'fraction>1',int((g.park_property_fraction>1).sum()),'invalid geom',int((~g.geometry.is_valid).sum()),'empty',int(g.geometry.is_empty.sum()))
print('all bounds',g.total_bounds,'crs',g.crs)
print('source notes unique',g.geography_support.unique().tolist(),g.park_data_semantics.unique().tolist())
# Counts and summaries by borough
for b,s in g.groupby('boroname'):
 print('\n',b)
 park=s.park_property_m2.sum(); inferred=s.park_property_m2/s.park_property_fraction.replace(0,np.nan)
 area=np.array([abs(__import__('pyproj').Geod(ellps='WGS84').geometry_area_perimeter(x)[0]) for x in s.geometry])
 print({'n':len(s),'sum_park_m2':park,'total_polygon_m2':area.sum(),'area_weighted_pct':100*park/area.sum(),'median_pct':100*s.park_property_fraction.median(),'mean_pct':100*s.park_property_fraction.mean(),'zero':int((s.park_property_fraction==0).sum()),'gt50':int((s.park_property_fraction>.5).sum()),'gt10':int((s.park_property_fraction>.1).sum())})
# classes
edges=[0,.02,.05,.10,.25,.50,1.0000001]
labels=['0','>0–2','>2–5','>5–10','>10–25','>25–50','>50–100']
def cl(x):
 if x==0:return labels[0]
 return labels[np.searchsorted(edges[1:],x,side='left')+1]
g['class']=g.park_property_fraction.map(cl)
print('class totals',g['class'].value_counts().reindex(labels).fillna(0).astype(int).to_dict())
print('class borough',pd.crosstab(g.boroname,g['class']).reindex(columns=labels,fill_value=0).to_dict())
print('top 15')
print(g.nlargest(15,'park_property_fraction')[['boroname','ntaname','park_property_m2','park_property_fraction']].assign(percent=lambda x:100*x.park_property_fraction).to_string(index=False))
# aggregate borough totals and compare arithmetic mean
for b in ['Brooklyn','Queens','Bronx']:
 s=g[g.boroname==b]; ar=np.array([abs(__import__('pyproj').Geod(ellps='WGS84').geometry_area_perimeter(x)[0]) for x in s.geometry]); print(b,100*s.park_property_m2.sum()/ar.sum())
