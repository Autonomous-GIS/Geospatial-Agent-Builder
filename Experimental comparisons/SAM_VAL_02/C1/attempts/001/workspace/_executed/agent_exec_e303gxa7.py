import os, geopandas as gpd, pandas as pd, numpy as np
from shapely.geometry import Point
from shapely.ops import polylabel
from pyproj import Geod
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tracts=gpd.read_file(os.path.join(base,'tracts_az.gpkg'))
tracts=tracts.loc[tracts.COUNTYFP.astype(str).str.zfill(3)=='013'].copy().reset_index(drop=True)
h=pd.read_csv(os.path.join(base,'hospitals.csv'))
h=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
h=h[h.latitude.notna()&h.longitude.notna()&h.latitude.between(-90,90)&h.longitude.between(-180,180)].reset_index(drop=True)
work_crs='EPSG:26912'; work=tracts.to_crs(work_crs)
locs={'centroid':work.geometry.centroid,
      'point_on_surface':work.geometry.representative_point(),
      'polylabel_50m':work.geometry.map(lambda p:polylabel(p,tolerance=50.0)),
      'census_internal_point':gpd.GeoSeries([Point(float(x),float(y)) for x,y in zip(tracts.INTPTLON,tracts.INTPTLAT)],crs='EPSG:4326').to_crs(work_crs)}
print('centroid outside',sum(not geom.covers(pt) for geom,pt in zip(work.geometry,locs['centroid'])))
print('all interior points covered', {k:all(geom.covers(pt) for geom,pt in zip(work.geometry,v)) for k,v in locs.items() if k!='centroid'})
geod=Geod(ellps='WGS84'); hlon=h.longitude.to_numpy(float); hlat=h.latitude.to_numpy(float)
res={}
for name,ser in locs.items():
    pts=gpd.GeoSeries(ser,crs=work_crs).to_crs('EPSG:4326')
    lon=np.array([p.x for p in pts]); lat=np.array([p.y for p in pts])
    x1,x2=np.broadcast_arrays(lon[:,None],hlon[None,:]); y1,y2=np.broadcast_arrays(lat[:,None],hlat[None,:])
    _,_,dist=geod.inv(x1.ravel(),y1.ravel(),x2.ravel(),y2.ravel())
    dist=dist.reshape(len(pts),len(h)); ix=dist.argmin(axis=1); km=dist[np.arange(len(ix)),ix]/1000
    res[name]=(pts,ix,km)
    print(name,'min/max km',km.min(),km.max())
# Build tract-level CSV with one distance/nearest facility per method; deltas from centroid
out=pd.DataFrame({'GEOID':tracts.GEOID.astype(str),'tract_name':tracts.NAMELSAD})
for name,(pts,ix,km) in res.items():
    out[f'{name}_distance_km']=km
    out[f'{name}_hospital_id']=h.iloc[ix].hospital_id.astype(str).to_numpy()
    out[f'{name}_hospital_name']=h.iloc[ix].name.astype(str).to_numpy()
    out[f'{name}_latitude']=[p.y for p in pts]
    out[f'{name}_longitude']=[p.x for p in pts]
basekm=res['centroid'][2]
for name in locs:
    if name=='centroid': continue
    d=res[name][2]-basekm
    out[f'{name}_delta_vs_centroid_km']=d
    out[f'{name}_pct_change_vs_centroid_pct']=np.divide(d,basekm,out=np.full_like(d,np.nan),where=basekm!=0)*100
out.to_csv(os.path.join(ws,'tract_distance_sensitivity.csv'),index=False,float_format='%.6f')
print('output',out.shape,os.path.getsize(os.path.join(ws,'tract_distance_sensitivity.csv')))
print('summary')
for name in [x for x in locs if x!='centroid']:
    d=res[name][2]-basekm; ab=np.abs(d)
    ids_diff=np.array(res[name][1]) != np.array(res['centroid'][1])
    print(name, {'mean_km':float(np.mean(res[name][2])),'median_km':float(np.median(res[name][2])),'mean_signed_delta':float(np.mean(d)),'median_signed_delta':float(np.median(d)),'mean_abs_delta_km':float(np.mean(ab)),'median_abs_delta_km':float(np.median(ab)),'p95_abs_delta_km':float(np.percentile(ab,95)),'max_abs_delta_km':float(ab.max()),'changed_nearest_facility_n':int(ids_diff.sum()),'changed_pct':float(ids_diff.mean()*100),'absdiff_over_1km':int((ab>1).sum()),'absdiff_over_5km':int((ab>5).sum()),'abs_pct_over_10':int((np.abs(d/basekm*100)>10).sum())})
# displacement from centroid using projected CRS
for name,ser in locs.items():
 if name!='centroid':
  shifts=np.array([a.distance(b)/1000 for a,b in zip(locs['centroid'],ser)])
  print('shift',name,'median/mean/p95/max km',np.median(shifts),np.mean(shifts),np.percentile(shifts,95),shifts.max())
