import geopandas as gpd,os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); c=gpd.read_file(root/'counties.geojson')
t=c.loc[c.GEOID.eq('42027')].geometry.iloc[0]
attr=r.county_geoid.eq('42027')
si=r.sindex.query(t,predicate='intersects'); sp=r.index.isin(si)
u=attr|sp
print('union n',u.sum(),'distinct id',r.loc[u,'LINEARID'].nunique(),'dupe rows',r.loc[u,'LINEARID'].duplicated().sum())
print('statuses counts',{'both':int((attr&sp).sum()),'code_only':int((attr&~sp).sum()),'mapped_only':int((sp&~attr).sum())})
print('county codes code only',r.loc[attr&~sp,'county_geoid'].value_counts().to_dict())
