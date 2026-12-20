import geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
nta=gpd.read_file(r/'nta_brooklyn.gpkg'); sch=gpd.read_file(r/'schools_brooklyn.gpkg')
print('neighborhood missing:',nta[['nta2020','ntaname']].isna().sum().to_dict(),'dupe codes',nta.nta2020.duplicated().sum())
print('schools missing',sch[['ATS','Name','Latitude','Longitude']].isna().sum().to_dict(),'ATS duplicates',sch.ATS.duplicated().sum())
# use shapely coverage
unary=nta.geometry.union_all()
inside=sch.geometry.apply(unary.covers)
print('schools covered',int(inside.sum()),'outside',int((~inside).sum()))
print('outside records',sch.loc[~inside,['ATS','Name','Latitude','Longitude']].to_dict('records'))
counts=gpd.sjoin(sch,nta[['nta2020','ntaname','geometry']],how='left',predicate='within')
print('joins unmatched',counts.nta2020.isna().sum(),'multiple',counts.index.value_counts().gt(1).sum())
print('max schools neighborhood',counts.groupby('ntaname').size().sort_values(ascending=False).head().to_dict())
print('source date stamps',nta[':created_at'].min(),nta[':updated_at'].max())