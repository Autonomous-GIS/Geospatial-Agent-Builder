import os,pathlib,pandas as pd,geopandas as gpd,numpy as np
from shapely.geometry import Point
from matplotlib import pyplot as plt
from matplotlib.patches import Patch
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); inp=pathlib.Path(os.environ['AGENT_DATA_DIR'])
out=pd.read_csv(ws/'tract_location_check.csv',dtype={'GEOID':'string','centroid_nearest_hospital_id':'string','representative_nearest_hospital_id':'string'})
h=pd.read_csv(inp/'hospitals.csv',dtype={'hospital_id':'string'})
h=h[(h.state.astype(str).str.strip().str.upper()=='AZ')&(h.status.astype(str).str.strip().str.upper()=='OPEN')].copy()
h=h[h.latitude.between(-90,90)&h.longitude.between(-180,180)]
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26912)
pts=[]
for rec in out.itertuples(index=False):
 for kind in ('centroid','representative'):
  p=gpd.GeoSeries([Point(getattr(rec,kind+'_longitude'),getattr(rec,kind+'_latitude'))],crs=4326).to_crs(26912).iloc[0]
  distances=np.array([p.distance(g) for g in hg.geometry])
  i=distances.argmin()
  hid=str(hg.iloc[i].hospital_id)
  claimed=str(getattr(rec,kind+'_nearest_hospital_id'))
  dist_report=float(getattr(rec,kind+'_nearest_distance_km'))
  if hid != claimed or abs(distances[i]/1000-dist_report)>2e-5:
   raise AssertionError((rec.GEOID,kind,hid,claimed,distances[i]/1000,dist_report))
print('Independent exhaustive Shapely check: 2,018 points, all nearest IDs and distances match (distance tolerance 0.02 m).')
# Generate visual samples: centroid exterior and greatest absolute point-representation distance delta.
tract=gpd.read_file(inp/'tracts_az.gpkg',layer='tracts')
tract['STATEFP']=tract.STATEFP.astype(str).str.zfill(2); tract['COUNTYFP']=tract.COUNTYFP.astype(str).str.zfill(3)
tract=tract[(tract.STATEFP=='04')&(tract.COUNTYFP=='013')].copy()
byid=tract.set_index(tract.GEOID.astype(str)).to_crs(26912)
ids=['04013816502',str(out.loc[out.distance_difference_rep_minus_centroid_km.abs().idxmax(),'GEOID'])]
fig,axs=plt.subplots(1,2,figsize=(10,5))
for ax,gid in zip(axs,ids):
 row=out[out.GEOID==gid].iloc[0]; poly=byid.loc[gid].geometry
 gpd.GeoSeries([poly],crs=26912).plot(ax=ax,facecolor='#e7e3da',edgecolor='#444',linewidth=1)
 c=gpd.GeoSeries([Point(row.centroid_longitude,row.centroid_latitude)],crs=4326).to_crs(26912).iloc[0]
 r=gpd.GeoSeries([Point(row.representative_longitude,row.representative_latitude)],crs=4326).to_crs(26912).iloc[0]
 ax.scatter([c.x],[c.y],marker='x',s=70,color='red',label='Centroid')
 ax.scatter([r.x],[r.y],marker='o',s=32,color='blue',label='Representative point')
 ax.set_title(gid); ax.set_aspect('equal'); ax.legend(fontsize=7); ax.axis('off')
fig.tight_layout(); dest=ws/'_audit_points.png'; fig.savefig(dest,dpi=130); plt.close(fig)
print('visual sample',ids,'plot',dest)
