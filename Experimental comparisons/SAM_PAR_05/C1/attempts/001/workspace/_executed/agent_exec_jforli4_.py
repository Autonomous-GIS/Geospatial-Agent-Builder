import os,geopandas as gpd,shapely
D=os.environ['AGENT_DATA_DIR'];t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'));k=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')]; b=k.total_bounds
r=gpd.read_file(os.path.join(D,'roads_wa.gpkg'),bbox=(b[0]-.06,b[1]-.06,b[2]+.06,b[3]+.06),columns=['LINEARID','geometry'])
g=r.geometry
print('shapely',shapely.__version__,'original dup',g.to_wkb().duplicated().sum())
print('normalized dup',pd.Series([shapely.to_wkb(shapely.normalize(x)) for x in g]).duplicated().sum())