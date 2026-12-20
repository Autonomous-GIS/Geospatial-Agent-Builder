import geopandas as gpd, pandas as pd, numpy as np, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); c=gpd.read_file(root/'counties.geojson')
t=c.loc[c.GEOID.eq('42027')].geometry.iloc[0]
attr=r.county_geoid.eq('42027')
# indexed candidate discovery, exact topological predicate on candidates
candidate_idx=r.sindex.query(t,predicate='intersects')
spatial=pd.Series(False,index=r.index); spatial.loc[candidate_idx]=True
print('attr rows',int(attr.sum()),'spatial rows',int(spatial.sum()),'sindex candidates',len(candidate_idx))
print('both',int((attr&spatial).sum()),'attr only',int((attr&~spatial).sum()),'spatial only',int((spatial&~attr).sum()),'neither',int((~attr&~spatial).sum()))
print('attr ids distinct',r.loc[attr,'LINEARID'].nunique(),'mapped IDs distinct',r.loc[spatial,'LINEARID'].nunique())
print('discordant row key samples attr-only',r.loc[attr&~spatial,['LINEARID','FULLNAME','county_geoid','MTFCC']].head(8).to_dict('records'))
print('discordant row key samples spatial-only',r.loc[spatial&~attr,['LINEARID','FULLNAME','county_geoid','MTFCC']].head(8).to_dict('records'))
print('codes among mapped',r.loc[spatial,'county_geoid'].value_counts(dropna=False).to_dict())
print('LINEARID duplicates within selected attr/spatial',r.loc[attr,'LINEARID'].duplicated().sum(),r.loc[spatial,'LINEARID'].duplicated().sum())
# Check identical geometries or same IDs causing compare implications
print('duplicate IDs disagreement grouped')
ids=set(r.loc[attr&~spatial,'LINEARID'])|set(r.loc[spatial&~attr,'LINEARID'])
sub=r[r.LINEARID.isin(ids)]
print('discordant unique IDs',len(ids),'records represented',len(sub),'duplicate groups',int(sub.LINEARID.duplicated(keep=False).sum()))
