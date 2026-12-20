import os, json
import geopandas as gpd, rasterio
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
from matplotlib.lines import Line2D
from shapely.geometry import box
from rasterio.warp import transform_bounds
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
g=gpd.read_file(os.path.join(D,'H02_regional.gpkg'))
h=g[g.huc12.notna()].copy(); h['huc12']=h.huc12.astype(str); h['tohuc']=h['tohuc'].astype('string')
target='020503061107'; upstream={target}
while True:
 n=len(upstream); upstream |= set(h.loc[h.tohuc.isin(upstream),'huc12'])
 if len(upstream)==n: break
up=h[h.huc12.isin(upstream)].copy()
o=gpd.read_file(os.path.join(D,'conestoga_outlet.gpkg'))
with rasterio.open(os.path.join(D,'H01_lancaster_dem.tif')) as r:
    bounds=r.bounds; dem_crs=r.crs
    b4326=transform_bounds(dem_crs,'EPSG:4326',*bounds)
# local projected files
h=h.to_crs('EPSG:26918'); up=h[h.huc12.isin(upstream)].copy(); g8=g[g.huc8.notna()].to_crs('EPSG:26918'); o=o.to_crs('EPSG:26918')
dem_box=box(*bounds)
# overview extents HUC8 polygons
fig,axs=plt.subplots(1,2,figsize=(15,8), gridspec_kw={'width_ratios':[1,1.35]})
ax=axs[0]
g8.plot(ax=ax,facecolor='#f3f3ef',edgecolor='#59636d',linewidth=1.1)
# emphasize lower susquehanna HUC8
focus=g8[g8.huc8=='02050306']; focus.boundary.plot(ax=ax,color='#2878a4',linewidth=2.1)
up.boundary.plot(ax=ax,color='#087e8b',linewidth=1.1)
o.plot(ax=ax,color='#d62828',markersize=44,marker='*',edgecolor='white',linewidth=.6,zorder=6)
ax.set_title('Regional reference units',fontsize=13,weight='bold')
ax.set_xlabel('UTM zone 18N (m)'); ax.set_ylabel('')
ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
# put huc8 labels
for _,r in g8.iterrows():
 p=r.geometry.representative_point(); ax.text(p.x,p.y,r['name']+'\n'+str(r.huc8),ha='center',va='center',fontsize=7,color='#31373b')
# local panel around basin plus nearby huc12 units
ax=axs[1]
h.plot(ax=ax,facecolor='#f0f0f0',edgecolor='#ffffff',linewidth=.6)
up.plot(ax=ax,facecolor='#75c9c2',edgecolor='#087e8b',linewidth=1.05)
# target unit highlight boundary
up[up.huc12==target].boundary.plot(ax=ax,color='#bb3e03',linewidth=2.2)
# DEM outline
x0,y0,x1,y1=bounds
ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,edgecolor='#6842a6',linewidth=1.7,linestyle='--',zorder=4))
o.plot(ax=ax,color='#d62828',markersize=62,marker='*',edgecolor='white',linewidth=.7,zorder=7)
# Labels short names for relevant HUC12
for _,r in up.iterrows():
 p=r.geometry.representative_point()
 label=str(r.huc12[-4:])+' '+r['name']
 ax.text(p.x,p.y,label,ha='center',va='center',fontsize=6.6,color='#172a2a',zorder=8,
         bbox=dict(boxstyle='round,pad=0.15',fc='white',ec='none',alpha=.75))
ax.set_title('HUC12 units routing to outlet HUC12 (topology)',fontsize=13,weight='bold')
ax.set_xlabel('UTM zone 18N (m)'); ax.set_ylabel('')
ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
# extent of study polygons
xmin,ymin,xmax,ymax=up.total_bounds; padx=(xmax-xmin)*.10; pady=(ymax-ymin)*.08
ax.set_xlim(xmin-padx,xmax+padx); ax.set_ylim(ymin-pady,ymax+pady)
legend=[Patch(facecolor='#75c9c2',edgecolor='#087e8b',label='HUC12 in upstream topology set (13)'),Patch(facecolor='#f0f0f0',edgecolor='#999',label='Other supplied HUC12'),Line2D([0],[0],color='#bb3e03',lw=2,label='Outlet HUC12: 020503061107'),Line2D([0],[0],marker='*',color='w',markerfacecolor='#d62828',markersize=12,label='Supplied outlet point'),Line2D([0],[0],color='#6842a6',lw=1.7,ls='--',label='DEM coverage (partial)')]
fig.legend(handles=legend,loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.55,.035),fontsize=9)
fig.suptitle('Conestoga River outlet: mapped hydrologic units are not an outlet delineation',fontsize=16,weight='bold',y=.98)
fig.text(.5,.005,'Upstream set selected by following WBD HUC12 “tohuc” links upstream from the HUC12 containing the point; shaded boundary is a reference-unit aggregation, not a DEM-derived basin.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.11,1,.93])
path=os.path.join(W,'conestoga_hydrologic_units_assessment.png'); fig.savefig(path,dpi=200,bbox_inches='tight'); plt.close(fig)
print(path)
