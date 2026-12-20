import os,json
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
p=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(exist_ok=True)
counties=gpd.read_file(p/'counties.geojson'); wa=counties[counties.STATEFP=='53'].copy()
roads=gpd.read_file(p/'roads_wa.gpkg',layer='roads')
print('WA roads features',len(roads),'states',roads.state_code.value_counts(dropna=False).to_dict(),'county null',roads.county_geoid.isna().sum())
print('WA county values',roads.county_geoid.nunique(),roads.county_geoid.value_counts().head(5).to_dict())
print('road type',roads.RTTYP.value_counts(dropna=False).to_dict());print('MTFCC',roads.MTFCC.value_counts(dropna=False).to_dict())
print('sample ids',roads[['state_code','county_geoid','FULLNAME','RTTYP','MTFCC']].head(4).to_dict('records'))
print('county GEOIDs sample',wa[['GEOID','NAME']].head().to_dict('records'))
