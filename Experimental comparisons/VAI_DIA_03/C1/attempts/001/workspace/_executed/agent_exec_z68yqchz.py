import geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(D,'tracts_fl.gpkg')); t=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')]
print(t.sort_values('AWATER',ascending=False)[['GEOID','NAME','NAMELSAD','ALAND','AWATER','MTFCC','FUNCSTAT']].head(12).to_string(index=False))
print('sum water',t.AWATER.sum()/1e6,'land',t.ALAND.sum()/1e6)
print(t[t.GEOID.str.contains('9900|9801|9812')][['GEOID','NAME','ALAND','AWATER','FUNCSTAT']].to_string(index=False))