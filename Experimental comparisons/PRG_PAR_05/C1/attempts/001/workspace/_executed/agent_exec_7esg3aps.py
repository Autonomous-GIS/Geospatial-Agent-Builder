import os,sqlite3,rasterio,geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(D/'landcover_wa.tif') as r: print('raster tags',r.tags(),'band',r.tags(1),'nodata',r.nodata,'dtype',r.dtypes[0],'crs',r.crs,'resolution',r.res)
con=sqlite3.connect(D/'tracts_wa.gpkg'); print('gpkg contents',con.execute('select table_name,data_type,identifier,description,srs_id from gpkg_contents').fetchall()); print('metadata tables',con.execute("select name from sqlite_master where type='table' and name like '%metadata%'").fetchall()); con.close()
g=gpd.read_file(D/'tracts_wa.gpkg'); print('fields',g.columns.tolist(),'tracts',len(g),'tract field vintage attrs?')
