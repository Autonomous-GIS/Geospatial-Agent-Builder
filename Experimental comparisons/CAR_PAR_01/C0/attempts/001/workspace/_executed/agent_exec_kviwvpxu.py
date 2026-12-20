import os, json, math, numpy as np, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from matplotlib import pyplot as plt
from matplotlib.colors import LightSource, Normalize
from matplotlib.patches import Polygon as MplPolygon
from matplotlib import patheffects as pe
from scipy.ndimage import distance_transform_edt

root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
feat=next(f for f in json.load(open(root+'/counties.geojson'))['features'] if f['properties'].get('GEOID')=='04019')
county_ll=shape(feat['geometry']); project=Transformer.from_crs('EPSG:4269','EPSG:26912',always_xy=True)
county=shp_transform(project.transform,county_ll)
minx,miny,maxx,maxy=county.bounds; res=150.0; pad=6500
left=math.floor((minx-pad)/res)*res; top=math.ceil((maxy+pad)/res)*res
w=int(math.ceil((maxx+pad-left)/res)); h=int(math.ceil((top-(miny-pad))/res)); tr=from_origin(left,top,res,res)
arr=np.full((h,w),-9999,dtype='float32')
with rasterio.open(root+'/elevation_az.tif') as src:
 reproject(source=rasterio.band(src,1),destination=arr,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=tr,dst_crs='EPSG:26912',dst_nodata=-9999,resampling=Resampling.bilinear,num_threads=2)
from rasterio.features import geometry_mask
inside=geometry_mask([county.__geo_interface__],out_shape=arr.shape,transform=tr,invert=True)
valid=(arr!=-9999)&inside
inds=distance_transform_edt(~valid,return_distances=False,return_indices=True)
elev=arr.copy(); elev[~valid]=arr[tuple(i[~valid] for i in inds)]
# Align rendered extent with the county bounds plus a clear border.
extent=[left,left+w*res,top-h*res,top]
plot_bounds=(minx-5000,maxx+5000,miny-5000,maxy+5000)
vmin,vmax=200,2800; norm=Normalize(vmin,vmax); cmap=plt.matplotlib.colors.LinearSegmentedColormap.from_list('desert_relief',[(0.00,'#514338'),(0.12,'#8d7559'),(0.28,'#b7a27b'),(0.46,'#92a07a'),(0.64,'#b5a56f'),(0.82,'#c9b38a'),(1.00,'#eee5d5')],N=256)
# Polygon boundary coordinates converted to line artists
def add_boundary(ax, lw=1.35):
 def draw_poly(poly):
  x,y=poly.exterior.xy; ax.plot(x,y,color='#fff7e8',lw=lw+1.1,zorder=6,solid_joinstyle='round')
  ax.plot(x,y,color='#242a27',lw=lw,zorder=7,solid_joinstyle='round')
 if county.geom_type=='Polygon': draw_poly(county)
 else:
  for g in county.geoms: draw_poly(g)
def relief(az,alt,z):
 ls=LightSource(azdeg=az,altdeg=alt)
 rgba=ls.shade(elev,cmap=cmap,norm=norm,blend_mode='overlay',vert_exag=z,dx=res,dy=res)
 rgba[...,3]=valid.astype(float)
 return rgba
def xy(lon,lat): return project.transform(lon,lat)
def mapbase(ax, az,alt,z, labels=False):
 ax.imshow(relief(az,alt,z),extent=extent,origin='upper',interpolation='bilinear',zorder=1)
 ax.set_xlim(plot_bounds[0],plot_bounds[1]); ax.set_ylim(plot_bounds[2],plot_bounds[3]); ax.set_aspect('equal')
 ax.set_facecolor('#f5f2e9'); ax.set_xticks([]); ax.set_yticks([])
 for s in ax.spines.values(): s.set_visible(False)
 add_boundary(ax,0.9 if not labels else 1.25)
 if labels:
  labelspec=[('TUCSON',-110.97,32.22,0,0,'center'),('SANTA CATALINA\nMOUNTAINS',-110.90,32.44,0,0,'center'),('RINCON\nMOUNTAINS',-110.55,32.18,0,0,'center'),('SANTA RITA\nMOUNTAINS',-110.78,31.78,0,0,'center'),('BABOQUIVARI\nMOUNTAINS',-111.58,31.78,0,0,'center')]
  for text,lon,lat,dx,dy,ha in labelspec:
   x,y=xy(lon,lat); t=ax.text(x+dx*1000,y+dy*1000,text,ha=ha,va='center',fontsize=8.2 if text=='TUCSON' else 7.1,color='#fffdf4',fontweight='bold' if text=='TUCSON' else 'medium',linespacing=0.92,zorder=9)
   t.set_path_effects([pe.withStroke(linewidth=2.8,foreground='#26332e',alpha=.92)])
 # north arrow in clear upper-right map margin
 ax.annotate('N',xy=(.953,.925),xytext=(.953,.84),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=9,fontweight='bold',color='#28312f',arrowprops=dict(arrowstyle='-|>',lw=1.5,color='#28312f',shrinkA=4,shrinkB=3),zorder=10)
 # scale bar placed just inside map frame; projected units are metres
 x0=plot_bounds[0]+8500; y0=plot_bounds[2]+5700; length=20000
 ax.plot([x0,x0+length],[y0,y0],color='white',lw=5,zorder=10,solid_capstyle='butt')
 ax.plot([x0,x0+length],[y0,y0],color='#242a27',lw=2.1,zorder=11,solid_capstyle='butt')
 ax.plot([x0,x0],[y0-750,y0+750],color='#242a27',lw=1.4,zorder=11)
 ax.plot([x0+length,x0+length],[y0-750,y0+750],color='#242a27',lw=1.4,zorder=11)
 tt=ax.text(x0+length/2,y0+1600,'20 km',ha='center',va='bottom',fontsize=8.5,color='#242a27',zorder=12,fontweight='semibold')
 tt.set_path_effects([pe.withStroke(linewidth=2.5,foreground='#f5f2e9')])

# Main map (recommended balanced light)
fig=plt.figure(figsize=(12.4,8.2),facecolor='#f5f2e9')
fig.text(.075,.947,'PIMA COUNTY  /  ARIZONA',fontsize=10,color='#8c5838',fontweight='bold',family='DejaVu Sans',va='top')
fig.text(.075,.910,'Land of basins & sky islands',fontsize=26,color='#202a29',fontweight='bold',family='DejaVu Sans',va='top')
fig.text(.077,.868,'Terrain relief  •  elevation in metres  •  NAD83 / UTM zone 12N',fontsize=10.5,color='#58615c',va='top')
ax=fig.add_axes([.055,.195,.89,.635]); mapbase(ax,315,40,1.25,labels=True)
# bottom elevation scale
cax=fig.add_axes([.17,.112,.59,.018]); sm=plt.cm.ScalarMappable(norm=norm,cmap=cmap); cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=[250,500,1000,1500,2000,2500])
cb.outline.set_visible(False); cb.ax.tick_params(labelsize=8,length=2,color='#66706c',labelcolor='#4b5551',pad=4)
fig.text(.79,.121,'ELEVATION (m)',fontsize=8,color='#515b57',fontweight='bold',va='center')
fig.text(.075,.064,'Relief shading: azimuth 315°  •  altitude 40°  •  vertical exaggeration 1.25×',fontsize=9,color='#4d5752')
fig.text(.075,.038,'Boundary: supplied county polygons  |  Elevation: supplied Arizona DEM  |  Cartographic rendering; not for navigation',fontsize=8,color='#717873')
fig.savefig(out+'/pima_terrain_map.png',dpi=240,facecolor=fig.get_facecolor(),bbox_inches='tight',pad_inches=.16)
plt.close(fig)

# Parameter comparison: same extent and elevation colour stretch; side-by-side panels.
fig=plt.figure(figsize=(13.2,8.4),facecolor='#f5f2e9')
fig.text(.07,.95,'RELIEF SETTINGS  /  SIDE-BY-SIDE',fontsize=10,color='#8c5838',fontweight='bold',va='top')
fig.text(.07,.912,'Same terrain, different light',fontsize=24,color='#202a29',fontweight='bold',va='top')
fig.text(.072,.872,'Elevation colours and map extent are held constant so the effect of hillshade settings is directly comparable.',fontsize=10,color='#58615c',va='top')
axes=[fig.add_axes([.035,.405,.455,.295]),fig.add_axes([.51,.405,.455,.295])]
mapbase(axes[0],315,40,1.0,False); mapbase(axes[1],270,25,1.6,False)
fig.text(.055,.735,'A  /  BALANCED, OBLIQUE LIGHT',ha='left',va='bottom',fontsize=9.3,fontweight='bold',color='#8c5838')
fig.text(.485,.735,'315° azimuth  •  40° altitude  •  1.0× Z',ha='right',va='bottom',fontsize=8.5,color='#58615c')
fig.text(.53,.735,'B  /  LOW, STRONGER RELIEF',ha='left',va='bottom',fontsize=9.3,fontweight='bold',color='#8c5838')
fig.text(.96,.735,'270° azimuth  •  25° altitude  •  1.6× Z',ha='right',va='bottom',fontsize=8.5,color='#58615c')
cax=fig.add_axes([.18,.235,.57,.018]); cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal',ticks=[250,500,1000,1500,2000,2500]); cb.outline.set_visible(False); cb.ax.tick_params(labelsize=8,length=2,color='#66706c',labelcolor='#4b5551',pad=4)
fig.text(.77,.244,'ELEVATION (m)',fontsize=8,color='#515b57',fontweight='bold',va='center')
fig.text(.072,.14,'Same projection, extent, boundary and 200–2,800 m colour range in both panels.',fontsize=9,color='#4d5752')
fig.text(.072,.105,'A is recommended for general-purpose viewing; B emphasizes slope at the cost of deeper shadows.',fontsize=9,color='#4d5752')
fig.savefig(out+'/parameter_comparison.png',dpi=240,facecolor=fig.get_facecolor(),bbox_inches='tight',pad_inches=.15)
plt.close(fig)

notes='''# Pima County terrain-relief map — cartography notes

## Deliverables
- `pima_terrain_map.png` — finished county relief map.
- `parameter_comparison.png` — controlled comparison of two hillshade settings.

## Inputs and processing
- **Elevation:** `elevation_az.tif` (single-band Float32, EPSG:4269 / NAD83 geographic coordinates; source nodata −9999). Values within the county range from about **201 to 2,782 m**; elevation units are interpreted as metres from the supplied values.
- **Boundary:** `counties.geojson`, selecting Pima County by GEOID **04019** (Arizona, county 019). The county outline is used to mask the terrain and is drawn on top for legibility.
- **Projection:** NAD83 / UTM zone 12N (**EPSG:26912**), appropriate for this location and for preserving local shape and scale.
- **Raster handling:** Elevation was bilinearly reprojected onto a 150 m projected grid for rendering, then clipped to the county polygon. The supplied elevation raster was not modified. The 150 m output is a cartographic resampling, not a claim of source accuracy.
- **Hypsometric tint:** A continuous muted desert/earth elevation palette (sand, sage, ochre, pale highlands), with a shared fixed display range of 200–2,800 m across both maps. The legend is in metres.

## Relief settings compared
Both comparison panels keep the same terrain, elevation palette/range, projection, extent, boundary, and scale; only hillshade illumination/exaggeration changes.

| Setting | Azimuth | Altitude | Vertical exaggeration | Visual effect |
|---|---:|---:|---:|---|
| A — balanced, oblique light | 315° | 40° | 1.0× | Moderate modelling with relatively even detail and restrained shadowing. |
| B — low, stronger relief | 270° | 25° | 1.6× | More emphatic slope contrast and deeper shadows; visually dramatic but can obscure detail on shaded slopes. |

The finished map uses a gently enhanced variant of A (**315° / 40° / 1.25×**) to make the county's mountain blocks and intervening basins read clearly without the heavier shadowing of B. The Tucson basin and surrounding ranges are identified for orientation. A north arrow and 20 km scale bar are included.

## Reading cautions
Hillshade is directional: changing illumination reverses or suppresses the apparent prominence of some slopes, so it should be read with the elevation tint rather than as elevation data by itself. The rendering is intended for visualization, not surveying or navigation. County geometry and DEM resolution/accuracy are inherited from the supplied files; no independent boundary or elevation validation was performed.
'''
open(out+'/cartography_notes.md','w').write(notes)
print('saved',[(f,os.path.getsize(out+'/'+f)) for f in ['pima_terrain_map.png','parameter_comparison.png','cartography_notes.md']])