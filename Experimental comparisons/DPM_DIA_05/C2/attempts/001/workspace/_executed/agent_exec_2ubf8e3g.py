import geopandas as gpd,pandas as pd,shapely,os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); k=r[r.county_geoid=='53033']; other=r[r.LINEARID.isin(k.LINEARID)&(r.county_geoid!='53033')]
print('extra row count',len(other),'other county group',other.county_geoid.value_counts().head(10).to_dict(),'IDs',other.LINEARID.nunique())
ids=other.LINEARID.drop_duplicates().head(12).tolist()
for id in ids:
 z=r[r.LINEARID==id]
 print('\n',id,[(row.county_geoid,row.FULLNAME,row.MTFCC,row.geometry.length,row.geometry.geom_type) for row in z.itertuples()])
 print('equal',len(z)==2 and z.geometry.iloc[0].equals(z.geometry.iloc[1]),'intersects',z.geometry.iloc[0].intersects(z.geometry.iloc[-1]), 'coords ends', [(list(g.coords)[0],list(g.coords)[-1]) for g in z.geometry])