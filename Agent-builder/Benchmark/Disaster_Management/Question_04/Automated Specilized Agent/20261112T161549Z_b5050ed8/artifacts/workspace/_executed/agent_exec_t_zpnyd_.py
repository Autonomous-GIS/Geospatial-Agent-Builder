import os
from pathlib import Path
import geopandas as gpd,pandas as pd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
f=gpd.read_file(D/'ida_2021_lancaster_footprint.gpkg'); t=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg')
# analysis CRS based on Lancaster PA (UTM 18N); use union to prevent duplicate area from overlapping footprint polygons
f=f.to_crs('EPSG:26918'); t=t.to_crs('EPSG:26918')
fu=f.geometry.union_all()
records=[]
for _,r in t.iterrows():
 a=r.geometry.area; x=r.geometry.intersection(fu).area
 records.append({'GEOID':r.GEOID,'name':r.NAMELSAD,'pop':int(r.P1_001N),'tract_area_m2':a,'intersect_m2':x,'fraction':x/a if a else 0,'weighted_pop':int(r.P1_001N)*x/a if a else 0})
df=pd.DataFrame(records)
print('intersected tracts',len(df[df.intersect_m2>0]),'positive overlap area m2',df.intersect_m2.sum(),'flood union area',fu.area,'footprint sum area',f.geometry.area.sum(),'difference',f.geometry.area.sum()-fu.area)
print('whole-tract count',df.loc[df.intersect_m2>0,'pop'].sum())
print('fractional area weighted',df.weighted_pop.sum())
print('intersected detail')
print(df[df.intersect_m2>0].sort_values('GEOID').to_string(index=False))
print('draft',691230,'total',552984,'excess',691230-552984,'pct excess',(691230/552984-1)*100)
print('tract geom area sum',t.geometry.area.sum(),'county boundary area?')
# Investigate any overlaps among tracts or footprint feature overlaps
print('tract union area vs sum',t.geometry.union_all().area,t.geometry.area.sum())
print('foot feature count / sum intersect tract counts and pop by each raw feature')
# intersect with individual footprint polys, report intersections count and duplicated count exposure if full-tract sums repeated per flood polygon
s=gpd.sjoin(t[['GEOID','P1_001N','geometry']],f[['Id','geometry']],how='inner',predicate='intersects')
print('tract-feature pairs',len(s),'unique tracts',s.GEOID.nunique(),'sum of tract pop per pair',pd.to_numeric(s.P1_001N).sum(),'pair duplicates',s.GEOID.value_counts().max())
print('pair count by tract',s.GEOID.value_counts().sort_values(ascending=False).head(10).to_dict())