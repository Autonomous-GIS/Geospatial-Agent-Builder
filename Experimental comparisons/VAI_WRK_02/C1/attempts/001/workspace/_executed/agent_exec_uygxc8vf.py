import os,rasterio,geopandas as gpd,numpy as np
b=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(b,'counties.geojson')); c=g[(g.NAME=='Coconino') & (g.STATEFP=='04')]; print(c[['GEOID','NAME','STATEFP','CENSUSAREA']].to_dict('records'),len(c), c.geometry.iloc[0].is_valid if len(c) else None)
for f in ['elevation_az.tif','landcover_az.tif']:
 with rasterio.open(os.path.join(b,f)) as s:
  print(f,'nodata',s.nodata,'valid mask %',np.mean(s.read_masks(1)>0)*100)
  # sample window near center
  a=s.read(1,masked=True,out_shape=(min(1000,s.height),min(1000,s.width)))
  print('vals sample',np.unique(a.compressed())[:20], 'nuniq',len(np.unique(a.compressed())))