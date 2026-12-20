import geopandas as gpd, pandas as pd, os, pyogrio
r=os.environ['AGENT_DATA_DIR']
p=os.path.join(r,'tracts_wa.gpkg'); print(pyogrio.read_info(p,layer='tracts'))
p=os.path.join(r,'roads_wa.gpkg'); print(pyogrio.read_info(p,layer='roads'))
acs=pd.read_csv(os.path.join(r,'acs_wa.csv'),dtype={'GEOID':str})
print('ACS',len(acs),'King county records',sum(acs.GEOID.str.startswith('53033')),'state',acs.state.unique(),'cols missing',acs.isna().sum().to_dict())
t=gpd.read_file(os.path.join(r,'tracts_wa.gpkg'),layer='tracts',where="COUNTYFP = '033'")
print('King tracts',len(t),t.total_bounds,t.crs)
print('roads king count',len(gpd.read_file(os.path.join(r,'roads_wa.gpkg'),layer='roads',where="county_geoid = '53033'")))