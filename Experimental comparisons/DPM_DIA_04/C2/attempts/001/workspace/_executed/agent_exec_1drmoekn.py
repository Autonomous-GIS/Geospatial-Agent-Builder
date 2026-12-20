import geopandas as gpd, pandas as pd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); allr=gpd.read_file(base/'roads_pa.gpkg',layer='roads'); counties=gpd.read_file(base/'counties.geojson'); poly=counties.loc[counties.GEOID.eq('42027')].geometry.iloc[0]
r=allr.loc[allr.geometry.intersects(poly)].copy(); r['wkb']=r.geometry.map(lambda g:g.wkb)
groups=r.groupby('wkb',sort=False)
dup=groups.filter(lambda g:len(g)>1)
print('duplicate geom rows',len(dup),'groups',dup.wkb.nunique(),'sizes',dup.groupby('wkb').size().value_counts().to_dict())
print(dup.drop(columns=['geometry','wkb']).head(20).to_string(index=False))
# attr differences per exact geom group
for col in ['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']:
 print(col, dup.groupby('wkb')[col].nunique(dropna=False).value_counts().sort_index().to_dict())
print('id multiplicity per exact geom group',dup.groupby('wkb').LINEARID.nunique().value_counts().to_dict())
