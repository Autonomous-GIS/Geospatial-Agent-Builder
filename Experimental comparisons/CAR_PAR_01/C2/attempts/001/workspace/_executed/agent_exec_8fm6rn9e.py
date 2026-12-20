import os, json, math, pathlib, warnings
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from shapely.geometry import shape
from shapely.ops import transform as geom_transform
from pyproj import Transformer
from scipy.ndimage import convolve, correlate
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Polygon as MplPolygon

root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
feature=next(f for f in json.load(open(root/'counties.geojson'))['features'] if f['properties'].get('GEOID')=='04019')
poly_ll=shape(feature['geometry'])
tx=Transformer.from_crs('EPSG:4326','EPSG:26912',always_xy=True).transform
poly=geom_transform(tx,poly_ll); xmin,ymin,xmax,ymax=poly.bounds
res=60.0
left=math.floor(xmin/res)*res; top=math.ceil(ymax/res)*res
width=int(math.ceil((xmax-left)/res)); height=int(math.ceil((top-ymin)/res))
transform=from_origin(left,top,res,res)
print('grid',width,height,'bounds',left,top-height*res,left+width*res,top)
# Warp directly from source to local metric grid; preserve source nodata.
dest=np.full((height,width),-9999.,dtype='float32')
with rasterio.open(root/'elevation_az.tif') as src:
 reproject(source=rasterio.band(src,1),destination=dest,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=transform,dst_crs='EPSG:26912',dst_nodata=-9999.,resampling=Resampling.bilinear,init_dest_nodata=True)
inside=geometry_mask([poly.__geo_interface__],out_shape=dest.shape,transform=transform,invert=True,all_touched=False)
valid=inside & np.isfinite(dest) & (dest!=-9999.)
# Surrounding data can contribute gradient at the administrative boundary, but only valid terrain pixels inside county are displayed.
valid_neighborhood=convolve(valid.astype('uint8'),np.ones((3,3),dtype='uint8'),mode='constant',cval=0)==9
z=dest.astype('float64')
# Horn 3x3 gradients; positive y derivative is northward (array row coordinate is southward).
# Kernels generate conventional eastward and northward elevation derivatives.
kx=np.array([[-1,0,1],[-2,0,2],[-1,0,1]],dtype=float)/(8*res)
ky=np.array([[1,2,1],[0,0,0],[-1,-2,-1]],dtype=float)/(8*res)
# invalid cells may be nodata; zero them only for convolution calculation, then invalidate any affected neighborhoods.
zcalc=np.where(valid,z,np.nan)
dzdx=correlate(zcalc,kx,mode='constant',cval=0.)
dzdy=correlate(zcalc,ky,mode='constant',cval=0.)
slope=np.arctan(np.hypot(dzdx,dzdy))
aspect=np.arctan2(-dzdx,-dzdy) # clockwise from north, downslope

def hillshade(azimuth,altitude):
 az=np.deg2rad(azimuth); alt=np.deg2rad(altitude)
 illum=np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect)
 return np.clip(illum,0,1)
shade_nw=hillshade(315,45); shade_sw=hillshade(225,35)
# invalid neighborhoods and outside county transparent.
mask=~(valid & valid_neighborhood)
vals=z[valid]
lo,hi=np.percentile(vals,[1,99])
print('valid cells',len(vals),'inside pixels',inside.sum(),'coverage',len(vals)/inside.sum(),'elev min max p1/p99',float(vals.min()),float(vals.max()),float(lo),float(hi),'valid inside mask fraction')
print('grid source valid outside edges?',int((inside & ~valid).sum()),'Horn valid',int((valid & valid_neighborhood).sum()))
# A restrained Arizona-like tint ramp, color mapped to source numbers (not labeled as meters).
colors=['#f3dfb0','#ddbc83','#c69869','#aab28d','#718b7f','#506a69']
cmap=LinearSegmentedColormap.from_list('desert_relief',colors,N=256)
norm=Normalize(vmin=lo,vmax=hi,clip=True)
rgba=cmap(norm(z))
# Multiply tint brightness by subdued simulated illumination (visual setting, not physical validation).
def rgb_for_shade(sh):
 factor=0.63+0.48*sh
 return np.clip(rgba[:,:,:3]*factor[:,:,None],0,1)
# The grid includes padded county bounding rect, mask beyond polygon.
extent=(left,left+width*res,top-height*res,top)
outline=[np.asarray(ring.coords) for ring in poly.geoms[0].exterior.geoms] if False else None

def draw_map(ax,shade,title,small=False):
 rgb=rgb_for_shade(shade)
 rgb[mask]=np.array([0.94,0.94,0.92])
 ax.imshow(rgb,extent=extent,origin='upper',interpolation='bilinear')
 # Draw county line (including any holes/islands if present)
 polys=list(poly.geoms) if poly.geom_type=='MultiPolygon' else [poly]
 for p in polys:
  x,y=p.exterior.xy; ax.plot(x,y,color='#303735',linewidth=1.0 if small else 1.35,zorder=4)
  for ring in p.interiors:
   x,y=ring.xy; ax.plot(x,y,color='#303735',linewidth=.7,zorder=4)
 padx=(xmax-xmin)*.015; pady=(ymax-ymin)*.02
 ax.set_xlim(xmin-padx,xmax+padx); ax.set_ylim(ymin-pady,ymax+pady); ax.set_aspect('equal')
 ax.set_facecolor('#efefea'); ax.set_xticks([]); ax.set_yticks([])
 for sp in ax.spines.values(): sp.set_visible(False)
 ax.set_title(title,loc='left',fontsize=12 if small else 15,fontweight='semibold',pad=8,color='#283532')
 # North indicator; fixed relative position in axes coordinates.
 ax.annotate('N',xy=(.95,.92),xytext=(.95,.82),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=10 if small else 11,fontweight='bold',color='#273432',arrowprops=dict(arrowstyle='-|>',lw=1.2,color='#273432'))
 # 20-km scale bar, drawing with projected UTM meters.
 x0=xmin+(xmax-xmin)*.055; y0=ymin+(ymax-ymin)*.055; L=20000
 ax.plot([x0,x0+L],[y0,y0],color='white',linewidth=4,solid_capstyle='butt',zorder=6)
 ax.plot([x0,x0+L],[y0,y0],color='#303735',linewidth=1.2,solid_capstyle='butt',zorder=7)
 ax.plot([x0,x0],[y0-500,y0+500],color='#303735',linewidth=1,zorder=7); ax.plot([x0+L,x0+L],[y0-500,y0+500],color='#303735',linewidth=1,zorder=7)
 ax.text(x0+L/2,y0+(ymax-ymin)*.025,'20 km',ha='center',va='bottom',fontsize=8 if small else 9,color='#273432',zorder=8,weight='semibold')

# Primary map
fig=plt.figure(figsize=(12.6,8.2),facecolor='#f5f4ef')
fig.suptitle('Pima County, Arizona',x=.10,y=.98,ha='left',fontsize=22,fontweight='bold',color='#263532')
fig.text(.10,.90,'Terrain relief  •  simulated northwest illumination (315° azimuth, 45° altitude)',ha='left',fontsize=11.5,color='#4e5a55')
ax=fig.add_axes([.075,.18,.82,.60]); draw_map(ax,shade_nw,'',False)
sm=ScalarMappable(norm=norm,cmap=cmap); sm.set_array([])
cax=fig.add_axes([.91,.24,.018,.48]); cb=fig.colorbar(sm,cax=cax)
cb.set_label('Source elevation values (units not supplied)',fontsize=9,labelpad=10)
cb.ax.tick_params(labelsize=8)
fig.text(.10,.062,'Supplied elevation_az.tif • county boundary from counties.geojson • NAD83 / UTM zone 12N',fontsize=8.5,color='#59645e')
fig.text(.10,.037,'Shading is illustrative; source vertical units and datum are undocumented. Values above/below color stretch (1st–99th percentile) are clipped.',fontsize=8,color='#59645e')
fig.savefig(ws/'pima_terrain_map.png',dpi=200,facecolor=fig.get_facecolor(),bbox_inches='tight')
plt.close(fig)
# Side-by-side settings, common extent, tint stretch and colorbar.
fig=plt.figure(figsize=(14,7.8),facecolor='#f5f4ef')
fig.suptitle('How illumination changes the same terrain',x=.08,y=.96,ha='left',fontsize=21,fontweight='bold',color='#263532')
fig.text(.08,.91,'Elevation tint, grid, county boundary and color stretch held constant; only hillshade azimuth and altitude vary.',fontsize=10.5,color='#4e5a55')
ax1=fig.add_axes([.055,.19,.43,.66]); draw_map(ax1,shade_nw,'A  •  NW light — 315° / 45°',True)
ax2=fig.add_axes([.515,.19,.43,.66]); draw_map(ax2,shade_sw,'B  •  SW light — 225° / 35°',True)
cbax=fig.add_axes([.955,.31,.015,.42]); cb=fig.colorbar(sm,cax=cbax); cb.set_label('Source elevation values (units not supplied)',fontsize=8,labelpad=7); cb.ax.tick_params(labelsize=7)
fig.text(.08,.08,'NW light emphasizes northwest-facing relief; SW light reverses shadow emphasis. These are display choices, not evidence of aspect, slope accuracy, or real sun conditions.',fontsize=9,color='#4e5a55')
fig.text(.08,.05,'Source elevation values used with a 1:1 numerical vertical-to-horizontal scale for rendering only; actual vertical units are unknown.',fontsize=8.5,color='#59645e')
fig.savefig(ws/'parameter_comparison.png',dpi=200,facecolor=fig.get_facecolor(),bbox_inches='tight')
plt.close(fig)
print('saved',[(p.name,p.stat().st_size) for p in ws.glob('*.png')])
