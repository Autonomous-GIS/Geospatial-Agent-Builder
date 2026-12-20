import geopandas as gpd,os, pandas as pd
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_az.gpkg')
r['wkb']=r.geometry.to_wkb(); dup=r[r.wkb.duplicated(False)]
print('duplicates records',len(dup),'groups',dup.wkb.nunique()); print('across geoid duplicate groups',sum(g.county_geoid.nunique()>1 for _,g in dup.groupby('wkb')),'within groups',sum(g.county_geoid.nunique()==1 for _,g in dup.groupby('wkb')))
print('MTFCC duplicate class consistency',sum(g.MTFCC.nunique()>1 for _,g in dup.groupby('wkb')))
print(dup.groupby('wkb').size().value_counts().head().to_dict())