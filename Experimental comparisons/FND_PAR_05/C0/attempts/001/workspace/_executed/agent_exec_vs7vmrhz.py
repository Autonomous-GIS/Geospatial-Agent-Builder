import os,json,numpy as np,rasterio
from rasterio.warp import transform_geom, reproject, Resampling
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
D=os.environ['AGENT_DATA_DIR']
county=next(f for f in json.load(open(os.path.join(D,'counties.geojson')))['features'] if f['properties']['GEOID']=='53033')
geom=shape(county['geometry'])
tr=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True).transform
geom5070=shp_transform(tr,geom)
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as lc:
 win=from_bounds(*geom5070.bounds,transform=lc.transform).round_offsets().round_lengths()
 win=Window(max(0,int(win.col_off)),max(0,int(win.row_off)), min(int(win.width),lc.width-max(0,int(win.col_off))),min(int(win.height),lc.height-max(0,int(win.row_off))))
 profile=lc.profile
 arr=lc.read(1,window=win)
 transform=lc.window_transform(win)
 county_mask=geometry_mask([mapping(geom5070)],out_shape=arr.shape,transform=transform,invert=True,all_touched=False)
 print('crop',arr.shape,'valid classes',np.unique(arr,return_counts=True),'county pix',county_mask.sum())
 elev=np.full(arr.shape,-9999,dtype='float32')
 with rasterio.open(os.path.join(D,'elevation_wa.tif')) as dem:
  reproject(source=rasterio.band(dem,1),destination=elev,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=transform,dst_crs=lc.crs,dst_nodata=-9999,resampling=Resampling.bilinear)
 print('elev valid',((elev!=-9999)&county_mask).sum(),'missing',((elev==-9999)&county_mask).sum(), 'elev range',elev[county_mask&(elev!=-9999)].min(),elev[county_mask&(elev!=-9999)].max())
 # Horn slope with edge differences; valid all 3x3 using scipy
 from scipy.ndimage import convolve
 # weighted derivative Horn
 z=elev.copy(); valid=(z!=-9999)
 # validity convolution
 n=convolve(valid.astype('uint8'),np.ones((3,3),dtype='uint8'),mode='constant',cval=0)
 # pad values and calculate
 z=np.where(valid,z,0)
 dxk=np.array([[-1,0,1],[-2,0,2],[-1,0,1]],dtype='float32')/8/30
 dyk=np.array([[1,2,1],[0,0,0],[-1,-2,-1]],dtype='float32')/8/30
 dx=convolve(z,dxk,mode='nearest'); dy=convolve(z,dyk,mode='nearest')
 slope=np.hypot(dx,dy)*100
 slopevalid=(n==9)&county_mask
 landvalid=county_mask&(arr!=0)
 dev=landvalid&np.isin(arr,[21,22,23,24])
 joint=dev&slopevalid
 print('county valid lc pix',landvalid.sum(),'outside 0', (county_mask&(arr==0)).sum(),'terrain valid pix',slopevalid.sum(),'joint developed',joint.sum(),'developed pixels',dev.sum())
 print('lc developed valid coverage %',100*joint.sum()/dev.sum())
 for t in [15,30]:
  num=(joint&(slope>=t)).sum()
  print(t,'num',num,'den',joint.sum(),'share',num/joint.sum()*100,'area km2',num*.0009,'dev area km2',joint.sum()*.0009)
