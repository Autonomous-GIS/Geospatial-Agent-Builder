import geopandas as gpd,pandas as pd,os
p=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(p+'/counties.geojson'); wa=c[c.STATEFP=='53'].copy(); print(len(wa),wa[['GEOID','NAME','CENSUSAREA']].sort_values('NAME').to_string(index=False))
r=gpd.read_file(p+'/roads_wa.gpkg'); print(r.state_code.value_counts().head().to_dict()); print(r.county_geoid.isna().sum(),r.county_geoid.nunique()); print(r.MTFCC.value_counts().head(20).to_dict())
