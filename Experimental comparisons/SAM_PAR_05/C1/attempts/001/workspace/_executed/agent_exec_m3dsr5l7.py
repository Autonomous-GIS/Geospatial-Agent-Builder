import os,geopandas as gpd,shapely,pandas as pd
D=os.environ['AGENT_DATA_DIR'];t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'));k=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')]; b=k.total_bounds
r=gpd.read_file(os.path.join(D,'roads_wa.gpkg'),bbox=(b[0]-.06,b[1]-.06,b[2]+.06,b[3]+.06),columns=['LINEARID','geometry'])
norm=pd.Series([shapely.to_wkb(shapely.normalize(x)) for x in r.geometry]);print('norm dup',norm.duplicated().sum())