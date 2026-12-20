import os, numpy as np, pandas as pd, geopandas as gpd, rasterio
from pathlib import Path
from shapely.geometry import Point
ws=Path(os.environ['AGENT_WORKSPACE']); r=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(r/'hospitals.csv'); county=gpd.read_file(r/'counties.geojson'); h=county[county.GEOID.astype(str)=='48201'].to_crs(26915).geometry.iloc[0]; win=h.buffer(25000); srcgeom=win.buffer(45000)
allp=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs=4326).to_crs(26915)
miss=allp.loc[~allp.geometry.intersects(srcgeom)]
print('omitted records',len(miss),'nearest projected distance from output window km',miss.geometry.distance(win).min()/1000)
print('omitted by nearest distance to harris in bands', [(lo,hi,int(((miss.geometry.distance(h)>=lo*1000)&(miss.geometry.distance(h)<hi*1000)).sum())) for lo,hi in [(0,70),(70,100),(100,200),(200,500)]])
with rasterio.open(ws/'harris_hospital_intensity.tif') as ds:
 m=ds.read(1)!=ds.nodata; rr,cc=np.nonzero(m); coords=np.column_stack([ds.xy(rr,cc)])
 # compare omitted-only intensity to current output, exact for local projected coordinates (outside continental-scale set contributes ~0)
 for band_idx,sigma_km in [(1,5),(2,15)]:
  current=ds.read(band_idx)[m].astype(float); total=np.zeros(len(coords)); sx=miss.geometry.x.to_numpy(); sy=miss.geometry.y.to_numpy(); sig=sigma_km*1000
  for start in range(0,len(coords),2048):
   b=coords[start:start+2048]; d2=(b[:,None,0]-sx[None,:])**2+(b[:,None,1]-sy[None,:])**2
   total[start:start+len(b)]=np.exp(-d2/(2*sig**2)).sum(axis=1)/(2*np.pi*sig**2)*1e6
  print('scale',sigma_km,'max omitted density',total.max(),'max fraction of selected surface',np.max(total/current),'mean fraction',np.mean(total/current))