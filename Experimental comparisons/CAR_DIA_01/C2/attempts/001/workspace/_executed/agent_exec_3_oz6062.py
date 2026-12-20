import os, pathlib, pandas as pd, geopandas as gpd, numpy as np, matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from scipy.spatial import cKDTree
from shapely.geometry import Point
from PIL import Image
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
raw=pd.read_csv(root/'hospitals.csv'); data=raw[(raw.state=='TX')&raw.county.isin(['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise'])].copy()
pts=gpd.GeoDataFrame(data,geometry=gpd.points_from_xy(data.longitude,data.latitude),crs=4326).to_crs(32614)
allcounties=gpd.read_file(root/'counties.geojson')
poly=allcounties[(allcounties.STATEFP.astype(str).str.zfill(2)=='48')&allcounties.NAME.isin(['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise'])].to_crs(32614)
j=gpd.sjoin(pts,poly[['NAME','geometry']],how='left',predicate='within'); counts=j.groupby('NAME').size().to_dict()
# Candidate label anchors maximizing distance to mapped points, staying inside county and away from boundary
xy=np.array([(q.x,q.y) for q in pts.geometry]); tree=cKDTree(xy); anchors={}
for _,r in poly.iterrows():
 geom=r.geometry; minx,miny,maxx,maxy=geom.bounds; cand=[]
 for x in np.arange(minx,maxx+1,4000):
  for y in np.arange(miny,maxy+1,4000):
   q=Point(x,y)
   if geom.contains(q) and geom.boundary.distance(q)>12000:
    dist=tree.query([[x,y]])[0][0]
    cand.append((dist,x,y))
 if cand: anchors[r['NAME']]=max(cand)[1:]
 else:
  rp=geom.representative_point(); anchors[r['NAME']]=(rp.x,rp.y)
# map extent
xmin,ymin,xmax,ymax=poly.total_bounds; padx=.035*(xmax-xmin); pady=.035*(ymax-ymin); extent=(xmin-padx,xmax+padx,ymin-pady,ymax+pady)
fig,ax=plt.subplots(figsize=(10,9),constrained_layout=True)
poly.plot(ax=ax,facecolor='#f4f6f8',edgecolor='#aab4bf',linewidth=.85,zorder=1)
ax.set(xlim=(extent[0],extent[1]),ylim=(extent[2],extent[3])); ax.set_aspect('equal'); ax.set_axis_off()
pts[pts.status.eq('OPEN')].plot(ax=ax,marker='o',color='#1769aa',markersize=26,alpha=.86,edgecolor='white',linewidth=.5,zorder=4)
pts[pts.status.eq('CLOSED')].plot(ax=ax,marker='X',color='#c0392b',markersize=44,alpha=.96,edgecolor='white',linewidth=.6,zorder=5)
for _,r in poly.iterrows():
 x,y=anchors[r.NAME]; n=counts.get(r.NAME,0); unit='record' if n==1 else 'records'
 ax.text(x,y,f"{r.NAME}\n{n} {unit}",ha='center',va='center',fontsize=8.1,color='#243341',weight='bold',zorder=8,
  bbox=dict(boxstyle='round,pad=0.13',facecolor='white',edgecolor='none',alpha=.84))
ax.set_title('Recorded hospital locations | Dallas–Fort Worth, Texas',fontsize=18,weight='bold',loc='left',pad=17)
ax.text(0,1.005,'11-county metropolitan scope • 178 records • 163 open, 15 closed',transform=ax.transAxes,fontsize=10.5,color='#52606d',va='bottom')
leg=[Line2D([0],[0],marker='o',linestyle='None',markerfacecolor='#1769aa',markeredgecolor='white',markersize=8,label='OPEN (163)'),Line2D([0],[0],marker='X',linestyle='None',markerfacecolor='#c0392b',markeredgecolor='white',markersize=9,label='CLOSED (15)')]
ax.legend(handles=leg,title='Recorded status',loc='upper left',frameon=True,framealpha=.97,facecolor='white',edgecolor='#d6dde4',fontsize=9,title_fontsize=9)
bar=32186.9; x0=extent[0]+.06*(extent[1]-extent[0]); y0=extent[2]+.045*(extent[3]-extent[2])
ax.plot([x0,x0+bar],[y0,y0],color='#243341',lw=3,solid_capstyle='butt',zorder=10)
for x in [x0,x0+bar]: ax.plot([x,x],[y0-1200,y0+1200],color='#243341',lw=1.4,zorder=10)
ax.text(x0+bar/2,y0+2500,'20 mi',ha='center',va='bottom',fontsize=8.5,color='#243341',zorder=10,path_effects=[pe.withStroke(linewidth=2,foreground='white')])
nx=extent[1]-.05*(extent[1]-extent[0]); ny=extent[3]-.10*(extent[3]-extent[2])
ax.annotate('N',xy=(nx,ny+12500),xytext=(nx,ny),ha='center',va='center',fontsize=10,weight='bold',color='#243341',arrowprops=dict(arrowstyle='-|>',color='#243341',lw=1.5),zorder=10)
fig.text(.01,.012,'County labels show records assigned by point-in-polygon; 3 county-field values disagree with mapped county.\nLocations are reported coordinates (EPSG:4326 transformed to UTM 14N for display); status and coverage dates are source-dependent.',fontsize=8.6,color='#52606d',va='bottom')
fig.savefig(ws/'dfw_hospitals_map.png',dpi=240,bbox_inches='tight',facecolor='white'); plt.close(fig)
# Comparison recreate
im1=Image.open(ws/'dfw_initial_map.png').convert('RGB'); im2=Image.open(ws/'dfw_hospitals_map.png').convert('RGB')
fig,axs=plt.subplots(1,2,figsize=(15,9),constrained_layout=True)
for ax,im,title in [(axs[0],im1,'INITIAL • uniform symbols'),(axs[1],im2,'IMPROVED • status + county context')]:
 ax.imshow(im); ax.axis('off'); ax.set_title(title,fontsize=13,weight='bold',pad=9)
fig.suptitle('Map comparison: recorded hospital locations in the DFW 11-county area',fontsize=17,weight='bold')
fig.text(.5,.005,'Improvement: explicit status legend, county-level spatial record counts, clearer hierarchy and scale context. Both views retain the same 178 records and study extent.',ha='center',fontsize=9,color='#52606d')
fig.savefig(ws/'map_comparison.png',dpi=180,bbox_inches='tight',facecolor='white'); plt.close(fig)
print('anchors/counts', {k: (round(v[0]),round(v[1]),counts.get(k)) for k,v in anchors.items()})
print([(f, (ws/f).stat().st_size) for f in ['dfw_hospitals_map.png','map_comparison.png']])
