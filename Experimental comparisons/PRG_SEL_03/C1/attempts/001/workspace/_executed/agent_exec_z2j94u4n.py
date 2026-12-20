import os, pyogrio, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
info=pyogrio.read_info(p/'roads_pa.gpkg',layer='roads')
c=gpd.read_file(p/'counties.geojson'); geom=c.loc[c.GEOID.astype(str)=='42027'].to_crs(info['crs']).geometry.iloc[0]
x=pyogrio.read_dataframe(p/'roads_pa.gpkg',layer='roads',columns=['LINEARID','state_code','county_geoid'],bbox=geom.bounds)
print('bbox candidates',len(x),'nulls',x.geometry.isna().sum(),'empty',x.geometry.is_empty.sum(),'invalid',(~x.geometry.is_valid).sum())
print('CRS info',info['crs'])
