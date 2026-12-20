import geopandas as gpd,pandas as pd,os
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg');r['wk']=r.geometry.to_wkb(); d=r[r.duplicated('wk',keep=False)].copy();print('duplicate member records',len(d),'extra duplicate rows',r.duplicated('wk').sum());print('duplicate groups',d.wk.nunique());print('class pairs top',d.MTFCC.value_counts().head().to_dict());print('counties rows',d.county_geoid.value_counts().head(10).to_dict());
for wk,g in d.groupby('wk').head(10).groupby('wk'):
 print(g[['LINEARID','county_geoid','MTFCC','RTTYP','FULLNAME']].to_dict('records'))
