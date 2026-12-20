import geopandas as gpd, os, pyproj
print('pyproj',pyproj.__version__,pyproj.datadir.get_data_dir(),pyproj.database.get_database_metadata('EPSG.VERSION'))
p=os.environ['AGENT_DATA_DIR']+'/park_property_area_nta.gpkg'; g=gpd.read_file(p); b=g[g.borocode.astype(str)=='3']
print('brooklyn rows',len(b),'ntas',b.nta2020.nunique(),b.boroname.value_counts().to_dict()); print('null geom',b.geometry.isna().sum(),'empty',b.geometry.is_empty.sum(),'valid',b.geometry.is_valid.sum())
try:
 x=b.to_crs('EPSG:2263'); print('reproject area',x.geometry.area.sum())
except Exception as e: print('ERR',repr(e))