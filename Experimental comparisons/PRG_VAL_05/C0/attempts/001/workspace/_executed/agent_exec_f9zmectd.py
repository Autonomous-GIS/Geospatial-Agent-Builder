import geopandas as gpd,os,pandas as pd,shapely,numpy as np
r=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg'))
h=pd.Series([shapely.to_wkb(x,hex=True) for x in r.geometry],index=r.index)
dups=r[h.duplicated(False)].copy();dups['_h']=h[h.duplicated(False)]
print('duplicate geom groups',dups._h.nunique(),'rows',len(dups))
print('same county groups',dups.groupby('_h').county_geoid.nunique().value_counts().to_dict())
print('same linearid groups',dups.groupby('_h').LINEARID.nunique().value_counts().to_dict())
print(dups[['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid','_h']].groupby('_h').head(4).head(12).drop(columns='_h').to_string(index=False))
# exact geometry duplicates same attrs total and length
same=dups.assign(full=dups.FULLNAME.fillna('')).groupby('_h').filter(lambda x: len(x)>1)
print('duplicates identical county/name/type/id rows',dups.assign(full=dups.FULLNAME.fillna('')).duplicated(['_h','LINEARID','full','RTTYP','MTFCC','county_geoid']).sum())