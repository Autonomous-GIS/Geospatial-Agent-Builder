import os, numpy as np, geopandas as gpd, rasterio, scipy
from scipy.ndimage import distance_transform_edt
from rasterio.windows import from_bounds, Window
from rasterio.features import rasterize, geometry_mask
from shapely.geometry import box
from shapely.ops import transform as shp_transform
from pyproj import Transformer
p=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
counties=gpd.read_file(p+'/counties.geojson').query("GEOID in ['04013','04005']").to_crs('EPSG:5070')
roads=gpd.read_file(p+'/roads_az.gpkg',columns=['county_geoid','geometry'])
# county results processed individually; roads in an additional 1.2-km halo prevent edge omission
rows=[]
scales=[100,500,1000]; tile=1000; halo=40; px=30
with rasterio.open(p+'/landcover_az.tif') as src:
  for _, crow in counties.iterrows():
    name=crow['NAME']; geoid=crow['GEOID']; geom=crow.geometry
    buffered=geom.buffer(1200)
    buffer_ll=gpd.GeoSeries([buffered],crs='EPSG:5070').to_crs('EPSG:4326').iloc[0]
    ix=roads.sindex.query(buffer_ll,predicate='intersects')
    candidates=roads.iloc[ix].copy().to_crs('EPSG:5070').reset_index(drop=True)
    sidx=candidates.sindex
    print('county',name,'candidate roads',len(candidates))
    b=geom.bounds
    w=from_bounds(*b, transform=src.transform).round_offsets().round_lengths()
    c0=max(0,int(w.col_off)); r0=max(0,int(w.row_off)); c1=min(src.width,int(w.col_off+w.width)); r1=min(src.height,int(w.row_off+w.height))
    totals={r:[0,0] for r in scales} # denominator, developed
    fullvalid=fulldev=0
    for row0 in range(r0,r1,tile):
      for col0 in range(c0,c1,tile):
        row1=min(r1,row0+tile); col1=min(c1,col0+tile)
        er0=max(0,row0-halo); ec0=max(0,col0-halo); er1=min(src.height,row1+halo); ec1=min(src.width,col1+halo)
        ew=Window(ec0,er0,ec1-ec0,er1-er0); et=src.window_transform(ew)
        # select local candidate lines for expanded tile bounds
        x0,y0=et.c,et.f
        x1=x0+ew.width*px; y1=y0-ew.height*px
        qids=sidx.query(box(x0,y1,x1,y0),predicate='intersects')
        road_shapes=[(candidates.geometry.iloc[i],1) for i in qids]
        roadmask=rasterize(road_shapes,out_shape=(int(ew.height),int(ew.width)),transform=et,fill=0,dtype='uint8')
        # Distance to nearest rasterized line pixel; 40-cell halo exceeds largest 1000m distance.
        dist=distance_transform_edt(roadmask==0,sampling=(px,px))
        # Extract core part
        rr0=row0-er0; cc0=col0-ec0; hh=row1-row0; ww=col1-col0
        dcore=dist[rr0:rr0+hh,cc0:cc0+ww]
        cw=Window(col0,row0,ww,hh); ct=src.window_transform(cw)
        lc=src.read(1,window=cw)
        county_mask=rasterize([(geom,1)],out_shape=(hh,ww),transform=ct,fill=0,dtype='uint8').astype(bool)
        valid=county_mask & (lc!=src.nodata)
        developed=valid & (lc>=21) & (lc<=24)
        fullvalid+=int(valid.sum()); fulldev+=int(developed.sum())
        for radius in scales:
          near=valid & (dcore<=radius)
          totals[radius][0]+=int(near.sum())
          totals[radius][1]+=int((near & (lc>=21) & (lc<=24)).sum())
    bg=fulldev/fullvalid
    for radius in scales:
      denom,dev=totals[radius]
      share=dev/denom if denom else float('nan')
      rows.append(dict(county=name,county_geoid=geoid,scale=f'within_{radius}m',distance_threshold_m=radius,
       valid_pixels_near_roads=denom,developed_pixels_near_roads=dev,
       developed_share_near_roads_pct=100*share,countywide_developed_share_pct=100*bg,
       difference_vs_county_pp=100*(share-bg),developed_enrichment_vs_county=share/bg if bg else float('nan'),
       nearroad_valid_area_km2=denom*px*px/1e6,county_valid_area_km2=fullvalid*px*px/1e6,
       county_area_near_roads_pct=100*denom/fullvalid))
    print(name,'valid/dev',fullvalid,fulldev,'bg%',100*bg,'near',totals)
import pandas as pd
res=pd.DataFrame(rows)
res.to_csv(out+'/road_development_sensitivity.csv',index=False,float_format='%.6f')
print(res.to_string(index=False))