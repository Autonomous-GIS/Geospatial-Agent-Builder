# Sampling interval sensitivity: repeat identical clipped centerlines at <=30 m and compare to <=15 m result.
import os,pathlib, numpy as np, geopandas as gpd, rasterio, shapely, pandas as pd
from rasterio.mask import mask
from shapely.geometry import mapping
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); C=['04013','04005']
ct=gpd.read_file(base/'counties.geojson'); ct=ct[ct.GEOID.isin(C)].to_crs('EPSG:5070'); gm={r.GEOID:r.geometry for _,r in ct.iterrows()}
rds=gpd.read_file(base/'roads_az.gpkg',layer='roads',columns=['county_geoid','geometry']); rds=rds[rds.county_geoid.isin(C)].to_crs('EPSG:5070')
for code in C:
 s=rds[rds.county_geoid==code].copy(); s['geometry']=shapely.intersection(s.geometry.array,gm[code]); s=s[s.geometry.notna()&~s.geometry.is_empty&(s.geometry.length>0)]
 L=np.asarray(s.geometry.length); n=np.maximum(1,np.ceil(L/30).astype(int)); N=int(n.sum()); off=np.cumsum(n)-n; rep=np.repeat(np.arange(len(s)),n); pos=np.arange(N)-np.repeat(off,n)
 pts=shapely.line_interpolate_point(s.geometry.array[rep],(pos+.5)*np.repeat(L/n,n)); xy=shapely.get_coordinates(pts)
 with rasterio.open(base/'landcover_az.tif') as ds:
  inv=~ds.transform; col=np.floor(inv.a*xy[:,0]+inv.b*xy[:,1]+inv.c).astype(int); row=np.floor(inv.d*xy[:,0]+inv.e*xy[:,1]+inv.f).astype(int); ok=(row>=0)&(row<ds.height)&(col>=0)&(col<ds.width); val=np.zeros(N,dtype='uint8')
  for blockid in np.unique(row[ok]//512):
   m=ok&(row//512==blockid); r0=int(blockid*512); block=ds.read(1,window=((r0,min(ds.height,r0+512)),(0,ds.width))); val[m]=block[row[m]-r0,col[m]]
 w=np.repeat(L/n,n); share=w[np.isin(val,[21,22,23,24])].sum()/w[val!=0].sum()
 print(code,'30m share',share,'15m share from delivered run',{'04013':.7577850931234463,'04005':.18314701397702285}[code],'difference percentage points',(share-{'04013':.7577850931234463,'04005':.18314701397702285}[code])*100,'unclassified_km',w[val==0].sum()/1000)
