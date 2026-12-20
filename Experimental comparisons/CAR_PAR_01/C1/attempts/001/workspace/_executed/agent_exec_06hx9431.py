import os, numpy as np, rasterio, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Polygon as MplPolygon
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from pyproj import CRS
from shapely.geometry import mapping
from matplotlib.ticker import FuncFormatter

base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
os.makedirs(out,exist_ok=True)
dem_path=os.path.join(base,'elevation_az.tif'); counties_path=os.path.join(base,'counties.geojson')
gdf=gpd.read_file(counties_path)
pima=gdf[gdf['NAME']=='Pima'].to_crs('EPSG:26912').geometry.iloc[0]
# Use 60 m display grid: the DEM is ~1 arc-second (roughly 26–31 m here); aggregation is a deliberate map-scale choice.
res=60.0
pad=8000.0
xmin,ymin,xmax,ymax=pima.bounds
xmin-=pad; ymin-=pad; xmax+=pad; ymax+=pad
width=int(np.ceil((xmax-xmin)/res)); height=int(np.ceil((ymax-ymin)/res))
transform=from_origin(xmin,ymax,res,res)
dst=np.full((height,width),-9999,dtype='float32')
with rasterio.open(dem_path) as src:
 reproject(source=rasterio.band(src,1), destination=dst, src_transform=src.transform, src_crs=src.crs,
          src_nodata=src.nodata, dst_transform=transform, dst_crs='EPSG:26912', dst_nodata=-9999,
          resampling=Resampling.bilinear, init_dest_nodata=True)
valid=dst!=-9999
# Inferred vertical units: metadata does not specify units, but Pima's plausible elevations support meter values.
z=dst.astype('float32'); z[~valid]=np.nan
# target DEM values treated as meters, grid is meters; compute gradients with north-up sign convention
dzr,dzc=np.gradient(z, res, res)
gx=dzc; gy=-dzr
slope=np.hypot(gx,gy)
# Rasterize county only after derivatives, retaining neighborhood context beyond boundary.
inside=geometry_mask([mapping(pima)],out_shape=(height,width),transform=transform,invert=True,all_touched=False)
valid_inside=inside & np.isfinite(z) & np.isfinite(slope)
# Ordered, restrained desert-to-highland elevation palette
colors=[(0.00,'#e8d6a6'),(0.13,'#d9c18d'),(0.30,'#b6b17e'),(0.48,'#8fa27b'),(0.66,'#6e8c78'),(0.82,'#a6ae9e'),(1.00,'#eee9dc')]
cmap=LinearSegmentedColormap.from_list('sonoran_elevation',colors)
vmin,vmax=200,2900
norm=Normalize(vmin=vmin,vmax=vmax,clip=True)
base_rgb=cmap(norm(np.nan_to_num(z,nan=vmin)))[...,:3]
def shade(altitude,azimuth=315):
 alt=np.deg2rad(altitude); az=np.deg2rad(azimuth)
 # Surface normal dotted with illumination vector; azimuth clockwise from north.
 nx=-gx/np.sqrt(1+gx*gx+gy*gy); ny=-gy/np.sqrt(1+gx*gx+gy*gy); nz=1/np.sqrt(1+gx*gx+gy*gy)
 hs=np.clip(nx*np.cos(alt)*np.sin(az)+ny*np.cos(alt)*np.cos(az)+nz*np.sin(alt),0,1)
 # Relative illumination keeps neutral flat ground near the same brightness in each panel.
 factor=np.clip(1.0+0.75*(hs-np.sin(alt)),0.48,1.28)
 rgb=np.clip(base_rgb*factor[...,None],0,1)
 rgb[~valid_inside]=np.array([0.94,0.93,0.90])
 return rgb
extent=(xmin,xmin+width*res,ymin,ymin+height*res)
# map style helpers
paper='#f1eee6'; ink='#303b3a'; muted='#596562'; border='#544d3d'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.titleweight':'bold','figure.facecolor':paper,'savefig.facecolor':paper})
# MAIN MAP
fig=plt.figure(figsize=(11,9),facecolor=paper)
ax=fig.add_axes([.075,.13,.85,.72])
ax.set_facecolor('#e5e2d9')
ax.imshow(shade(45),extent=extent,origin='upper',interpolation='bilinear')
# county outline
x,y=pima.exterior.xy; ax.plot(x,y,color=border,lw=1.35,zorder=5)
for ring in pima.interiors:
 x,y=ring.xy; ax.plot(x,y,color=border,lw=.8,zorder=5)
ax.set_xlim(xmin,xmin+width*res); ax.set_ylim(ymin,ymin+height*res); ax.set_aspect('equal')
ax.set_xticks([]);ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color('#938b7c');sp.set_linewidth(.8)
fig.text(.075,.925,'PIMA COUNTY  /  ARIZONA',fontsize=10,color='#887552',weight='bold', va='top',ha='left')
fig.text(.075,.883,'Desert basins, sky islands',fontsize=25,color=ink,weight='bold',va='top',ha='left')
fig.text(.075,.842,'Elevation tint with shaded relief  •  local UTM grid  •  60 m display raster',fontsize=10,color=muted,va='top',ha='left')
# subdued identification
ax.text(.49,.45,'PIMA COUNTY',transform=ax.transAxes,color='#f7f2e7',fontsize=11,weight='bold',ha='center',va='center',
        path_effects=[] if False else None, alpha=.9)
# north arrow top right
ax.annotate('N',xy=(.94,.91),xytext=(.94,.80),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=10,color=ink,weight='bold',arrowprops=dict(arrowstyle='-|>',color=ink,lw=1.4))
# scale bar 50 km, anchored lower-left
bar_len=50000
bx=xmin+0.06*(width*res); by=ymin+0.075*(height*res)
ax.plot([bx,bx+bar_len],[by,by],color='#282d2b',lw=3,solid_capstyle='butt',zorder=8)
ax.plot([bx,bx],[by-800,by+800],color='#282d2b',lw=1,zorder=8); ax.plot([bx+bar_len,bx+bar_len],[by-800,by+800],color='#282d2b',lw=1,zorder=8)
ax.text(bx+bar_len/2,by+2200,'50 km',ha='center',va='bottom',fontsize=9,color=ink,weight='bold')
# locator inset from supplied county layer, coordinates geographic
ins=fig.add_axes([.735,.16,.17,.18]); ins.set_facecolor('#f1eee6')
az=gdf[gdf['STATEFP']=='04'].to_crs('EPSG:4326')
az.plot(ax=ins,color='#d8d4c9',edgecolor='#aaa397',linewidth=.35)
gpd.GeoSeries([gdf[gdf.NAME=='Pima'].geometry.iloc[0]],crs=gdf.crs).plot(ax=ins,color='#ad8950',edgecolor=border,linewidth=.7)
ins.set_xlim(-115,-108.8);ins.set_ylim(31.2,37.2);ins.set_aspect('equal');ins.axis('off')
ins.text(.02,.99,'ARIZONA',transform=ins.transAxes,ha='left',va='top',fontsize=7,color=muted,weight='bold')
# color scale as separate horizontal bar
cax=fig.add_axes([.20,.095,.60,.022]); sm=plt.cm.ScalarMappable(norm=norm,cmap=cmap)
cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=[200,500,1000,1500,2000,2500,2900])
cb.set_label('Elevation (m; units inferred from values)',fontsize=9,color=muted,labelpad=5);cb.ax.tick_params(labelsize=8,length=0,colors=muted);cb.outline.set_visible(False)
fig.text(.075,.025,'Relief illumination: azimuth 315°  •  altitude 45°  •  vertical scale 1×',fontsize=8.5,color=muted,ha='left')
fig.text(.925,.025,'SOURCE: supplied Arizona DEM + county boundaries',fontsize=7.5,color=muted,ha='right')
fig.savefig(os.path.join(out,'pima_terrain_map.png'),dpi=220,bbox_inches=None)
plt.close(fig)
# COMPARISON PANELS
fig=plt.figure(figsize=(12,7.4),facecolor=paper)
fig.text(.07,.94,'RELIEF SETTINGS  /  SIDE-BY-SIDE',fontsize=10,color='#887552',weight='bold',va='top')
fig.text(.07,.895,'Same terrain, different light',fontsize=22,color=ink,weight='bold',va='top')
fig.text(.07,.85,'Elevation tint, azimuth, vertical scale, extent and blend held constant; illumination altitude varies.',fontsize=9.5,color=muted,va='top')
for i,(alt,title,desc) in enumerate([(30,'LOWER SUN  ·  30°','Longer shadows; stronger relief contrast.'),(60,'HIGHER SUN  ·  60°','Shorter shadows; gentler, more even modeling.')]):
 ax=fig.add_axes([.07+i*.46,.26,.42,.52]);ax.set_facecolor('#e5e2d9')
 ax.imshow(shade(alt),extent=extent,origin='upper',interpolation='bilinear')
 ax.plot(*pima.exterior.xy,color=border,lw=1.0,zorder=5)
 for ring in pima.interiors: ax.plot(*ring.xy,color=border,lw=.7,zorder=5)
 ax.set_xlim(xmin,xmin+width*res);ax.set_ylim(ymin,ymin+height*res);ax.set_aspect('equal');ax.set_xticks([]);ax.set_yticks([])
 for sp in ax.spines.values():sp.set_color('#aaa397');sp.set_linewidth(.7)
 fig.text(.07+i*.46,.80,title,fontsize=11,color=ink,weight='bold',ha='left')
 fig.text(.07+i*.46,.215,desc,fontsize=9,color=muted,ha='left')
# shared colorbar
cax=fig.add_axes([.22,.145,.56,.022]);cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal',ticks=[200,500,1000,1500,2000,2500,2900])
cb.set_label('Elevation tint (m; units inferred)',fontsize=8.5,color=muted,labelpad=4);cb.ax.tick_params(labelsize=7.5,length=0,colors=muted);cb.outline.set_visible(False)
fig.text(.07,.045,'Both panels: azimuth 315°  •  vertical scale 1×  •  same 60 m projected grid and tone treatment',fontsize=8,color=muted)
fig.savefig(os.path.join(out,'parameter_comparison.png'),dpi=220,bbox_inches=None)
plt.close(fig)
# quantitative checks and reproducibility notes
vals=z[valid_inside]
notes=f'''# Cartography notes — Pima County terrain relief

## Deliverables
- `pima_terrain_map.png` — elevation-tinted shaded relief with a Pima County boundary, Arizona locator, scale bar, and legend.
- `parameter_comparison.png` — identical area and elevation tint shown with two illumination altitudes.

## Source and coverage
- Elevation: supplied `elevation_az.tif`, a single-band Float32 GeoTIFF, EPSG:4269 (NAD83 geographic), approximately 1 arc-second pixel spacing; nodata `-9999`.
- County limits and locator: supplied `counties.geojson`; Pima County selected by county name and Arizona counties used for the locator.
- Elevation band has no declared unit metadata. Values within Pima range from about {vals.min():.0f} to {vals.max():.0f}. Their magnitude is consistent with meters for the local terrain, so the legend and processing assume meters; this is an informed inference, not verified source metadata.

## Processing and display
- Reprojected once from geographic NAD83 to **NAD83 / UTM zone 12N (EPSG:26912)**, an appropriate local projected CRS. Bilinear resampling to a 60 m square display grid was used; the supplied 1-arc-second source is roughly 26–31 m at this latitude. The 60 m grid is a display-scale generalization, not additional source detail.
- Working extent includes an 8 km margin beyond the county to support neighborhood derivatives. Elevation tint is clipped to the Pima County polygon for the map; the county outline is drawn above the raster.
- Hillshade was computed from projected elevation gradients (horizontal and vertical distances in meters), using a single directional light, azimuth clockwise from north. Illumination is treated as a visualization, not elevation data. A relative illumination tone multiplier is used to retain neutral brightness on flat terrain.
- Main map: azimuth **315°**, altitude **45°**, vertical scale **1×**.
- Comparison: same settings and color treatment, with altitude **30°** versus **60°** (azimuth **315°**, vertical scale **1×** in both). Lower altitude increases shadow/contrast and emphasizes relief; higher altitude gives shorter shadows and more even illumination.
- Elevation palette progresses from warm lowland tones through muted greens to pale high elevations. Legend range: 200–2,900 (inferred meters); values outside display limits are color-clipped.

## Checks and caveats
- Confirmed county geometry, source CRS, transform, resolution, nodata, and Pima elevation range. Derivatives were calculated in a projected metric grid and raster display was masked to county geometry.
- Elevation units, vertical accuracy, acquisition date, and processing history are not specified in the supplied raster metadata. Treat elevation labels as inferred, not authoritative. Unit uncertainty affects relief steepness: if elevations are not meters, vertical scaling should be revisited before analytical use.
- These are cartographic PNGs rather than analysis rasters. The 60 m resampling, interpolation, palette, and illumination affect appearance; shaded brightness does not encode height. Use the source DEM and independently verified units for quantitative analysis.
'''
open(os.path.join(out,'cartography_notes.md'),'w').write(notes)
print('Grid',width,height,'valid county pixels',int(valid_inside.sum()),'elev range',float(vals.min()),float(vals.max()),'median',float(np.median(vals)))
print('outputs',[(f,os.path.getsize(os.path.join(out,f))) for f in ['pima_terrain_map.png','parameter_comparison.png','cartography_notes.md']])