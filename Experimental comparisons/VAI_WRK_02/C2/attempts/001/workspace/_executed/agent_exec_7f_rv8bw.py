import os, math, json, pathlib, time, collections
import numpy as np, rasterio, fiona
from rasterio.transform import Affine
from rasterio.windows import Window
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling, transform_geom
from shapely.geometry import shape, Polygon, mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from collections import Counter
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
with fiona.open(root/'counties.geojson') as fc:
    feat=next(f for f in fc if f['properties'].get('GEOID')=='04005')
    aoi_src=shape(feat['geometry']); aoi_src_crs=fc.crs_wkt or fc.crs
    props=dict(feat['properties'])
with rasterio.open(root/'landcover_az.tif') as lc, rasterio.open(root/'elevation_az.tif') as elev:
    target_crs=lc.crs
    tx=Transformer.from_crs(aoi_src_crs,target_crs,always_xy=True)
    aoi=shp_transform(tx.transform,aoi_src)
    assert aoi.is_valid and not aoi.is_empty
    ox,oy=lc.transform.c,lc.transform.f; rx,ry=lc.transform.a,lc.transform.e
    assert rx>0 and ry<0 and lc.transform.b==0 and lc.transform.d==0
    col0=math.floor((aoi.bounds[0]-ox)/rx); col1=math.ceil((aoi.bounds[2]-ox)/rx)
    row0=math.floor((oy-aoi.bounds[3])/(-ry)); row1=math.ceil((oy-aoi.bounds[1])/(-ry))
    width,height=col1-col0,row1-row0
    dst_transform=Affine(rx,0,ox+col0*rx,0,ry,oy+row0*ry)
    print('grid',width,height,'offset',col0,row0,'transform',dst_transform,'source LC',lc.width,lc.height)
    # footprint geometries, with geographic elevation edges densified before CRS transform
    lc_fp=Polygon([lc.transform*(0,0),lc.transform*(lc.width,0),lc.transform*(lc.width,lc.height),lc.transform*(0,lc.height)])
    elev_bounds=elev.bounds
    x0,y0,x1,y1=elev_bounds
    pts=[]
    N=1000
    for i in range(N): pts.append((x0+(x1-x0)*i/N,y0))
    for i in range(N): pts.append((x1,y0+(y1-y0)*i/N))
    for i in range(N): pts.append((x1-(x1-x0)*i/N,y1))
    for i in range(N): pts.append((x0,y1-(y1-y0)*i/N))
    et=Transformer.from_crs(elev.crs,target_crs,always_xy=True)
    elev_fp=Polygon([et.transform(x,y) for x,y in pts])
    aoi_area=aoi.area
    lc_foot_area=aoi.intersection(lc_fp).area
    elev_foot_area=aoi.intersection(elev_fp).area
    joint_foot_area=aoi.intersection(lc_fp.intersection(elev_fp)).area
    print('geom areas',aoi_area/1e6,lc_foot_area/aoi_area*100,elev_foot_area/aoi_area*100,joint_foot_area/aoi_area*100)
    outpath=ws/'joint_coverage.tif'
    profile={'driver':'GTiff','width':width,'height':height,'count':1,'dtype':'uint8','crs':target_crs,'transform':dst_transform,'nodata':255,'compress':'deflate','predictor':2,'tiled':True,'blockxsize':512,'blockysize':512,'BIGTIFF':'IF_SAFER'}
    totals=Counter(); class_counts=Counter(); rowsize=256; start=time.time()
    geom_json=mapping(aoi)
    with rasterio.open(outpath,'w',**profile) as dst:
      for r in range(0,height,rowsize):
        h=min(rowsize,height-r); win=Window(0,r,width,h)
        tr=dst_transform*Affine.translation(0,r)
        aoi_mask=rasterize([(geom_json,1)],out_shape=(h,width),transform=tr,fill=0,all_touched=False,dtype='uint8').astype(bool)
        # Read LC native grid; outside source extent is invalid under boundless read.
        lcwin=Window(col0,row0+r,width,h)
        lcmask=lc.read_masks(1,window=lcwin,boundless=True)>0
        # Warp source elevation values with explicit nodata handling; nearest samples represent target-cell centers.
        ev=np.full((h,width),elev.nodata if elev.nodata is not None else np.nan,dtype='float32')
        reproject(source=rasterio.band(elev,1),destination=ev,src_transform=elev.transform,src_crs=elev.crs,
                  src_nodata=elev.nodata,dst_transform=tr,dst_crs=target_crs,dst_nodata=elev.nodata if elev.nodata is not None else np.nan,
                  resampling=Resampling.nearest,init_dest_nodata=True)
        emask=np.isfinite(ev)
        if elev.nodata is not None: emask &= (ev != elev.nodata)
        both=aoi_mask & lcmask & emask
        out=np.full((h,width),255,dtype='uint8'); out[aoi_mask]=0; out[both]=1
        dst.write(out,1,window=win)
        totals['aoi_cells']+=int(aoi_mask.sum())
        totals['landcover_valid_cells']+=int((aoi_mask&lcmask).sum())
        totals['elevation_valid_cells']+=int((aoi_mask&emask).sum())
        totals['joint_valid_cells']+=int(both.sum())
        totals['inside_aoi_missing_landcover']+=int((aoi_mask&~lcmask).sum())
        totals['inside_aoi_missing_elevation']+=int((aoi_mask&~emask).sum())
        totals['inside_aoi_missing_either']+=int((aoi_mask&~(lcmask&emask)).sum())
        vals=lc.read(1,window=lcwin,boundless=True)
        bc=Counter(vals[aoi_mask&lcmask].tolist()); class_counts.update(bc)
        if r%2048==0: print('processed row',r,'/',height,'elapsed',round(time.time()-start,1))
    print('counts',dict(totals),'classes',dict(sorted(class_counts.items())),'seconds',time.time()-start)
