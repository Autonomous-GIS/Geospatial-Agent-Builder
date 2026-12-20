import geopandas as gpd, pyogrio, os, pandas as pd
from pathlib import Path
R=Path(os.environ['AGENT_DATA_DIR'])
tracts=pyogrio.read_dataframe(R/'tracts_az.gpkg',where="COUNTYFP = '005'")
roads=pyogrio.read_dataframe(R/'roads_az.gpkg',where="county_geoid = '04005'",columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid'])
print('tracts',len(tracts),'roads',len(roads),'crs',roads.crs)
print(tracts[['GEOID','NAME','ALAND','AWATER']].to_string(index=False))
print(roads[['MTFCC','RTTYP']].value_counts(dropna=False).head(20))
