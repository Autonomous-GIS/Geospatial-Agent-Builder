import os, json, platform, warnings
import numpy as np, pandas as pd, geopandas as gpd, rasterio, matplotlib.pyplot as plt
from rasterio.mask import mask
from pyproj import __version__ as pyproj_version
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
rpath=os.path.join(D,'landcover_wa.tif'); cpath=os.path.join(D,'counties.geojson')
g=gpd.read_file(cpath)
king=g[g['GEOID'].astype(str)=='53033'].copy()
assert len(king)==1 and king.geometry.iloc[0].is_valid
with rasterio.open(rpath) as ds:
    # Raster and vector aligned in an equal-area projected CRS.
    king_proj=king.to_crs(ds.crs)
    arr, transform=mask(ds, king_proj.geometry, crop=True, filled=False, all_touched=False)
    raw=np.asarray(arr.data[0]); outside=np.ma.getmaskarray(arr)[0]
    valid=(~outside) & (raw != ds.nodata)
    vals=raw[valid]
    codes=[11,12,21,22,23,24,31,41,42,43,52,71,81,82,90,95]
    labels=['Open Water','Perennial Ice/Snow','Developed, Open Space','Developed, Low Intensity','Developed, Medium Intensity','Developed, High Intensity','Barren Land (Rock/Sand/Clay)','Deciduous Forest','Evergreen Forest','Mixed Forest','Shrub/Scrub','Grassland/Herbaceous','Pasture/Hay','Cultivated Crops','Woody Wetlands','Emergent Herbaceous Wetlands']
    colors=['#466f8a','#e8f3f8','#d9c2a3','#e4a75e','#d86e37','#bb3543','#9b958a','#9cba68','#246b45','#83a869','#b7a64d','#d3c66b','#b9a13e','#e2c34a','#2c8b76','#76c7a8']
    counts={int(k):int((vals==k).sum()) for k in codes}
    other=sorted(set(map(int,np.unique(vals)))-set(codes))
    total=int(valid.sum()); nodatacells=int((~outside & (raw==ds.nodata)).sum())
    pixel_area=abs(ds.transform.a*ds.transform.e-ds.transform.b*ds.transform.d)
    extent=(transform.c,transform.c+transform.a*arr.shape[2],transform.f+transform.e*arr.shape[1],transform.f)
    profile=ds.profile.copy(); raster_tags=ds.tags(); btags=ds.tags(1)
    raster_crs=ds.crs; nodata=ds.nodata; res=ds.res; shape=(ds.height,ds.width)
    bounds=ds.bounds
county_area=float(king_proj.geometry.area.iloc[0]); raster_area=total*pixel_area
rows=[]
for code,label in zip(codes,labels):
    n=counts[code]; area_m2=n*pixel_area
    rows.append({'class_code':code,'class_name':label,'pixel_count':n,'area_km2':area_m2/1e6,'area_ha':area_m2/1e4,'area_acres':area_m2/4046.8564224,'share_of_mapped_area_pct':100*n/total if total else 0})
areas=pd.DataFrame(rows)
csvpath=os.path.join(W,'king_landcover_areas.csv'); areas.to_csv(csvpath,index=False,float_format='%.6f')
print('count',total,'nodata inside',nodatacells,'pixel area',pixel_area,'raster land km2',raster_area/1e6,'vector km2',county_area/1e6,'delta pct',(raster_area/county_area-1)*100,'classes',other,'sum rows',areas.pixel_count.sum())
print('extent',extent,'shape',arr.shape,'raster resolution',res,'county census',king.CENSUSAREA.iloc[0],'nodatacells',nodatacells)
print(areas[['class_code','pixel_count','area_km2']].to_string(index=False))
# Map by class code; nodata and outside are transparent.
code_to_idx={c:i for i,c in enumerate(codes)}
classified=np.full(raw.shape, np.nan, dtype=np.float32)
for c,i in code_to_idx.items(): classified[valid & (raw==c)]=i
# downsample only for rendering; reported statistics use full resolution
stride=max(1,int(np.ceil(max(raw.shape)/1600)))
view=classified[::stride,::stride]
cmap=ListedColormap(colors); cmap.set_bad((0,0,0,0))
norm=BoundaryNorm(np.arange(-0.5,len(codes)+0.5,1), cmap.N)
fig=plt.figure(figsize=(13,10), facecolor='#f7f7f4')
ax=fig.add_axes([0.055,0.24,0.89,0.68], facecolor='#e7eef0')
ax.imshow(view, extent=extent, origin='upper', cmap=cmap, norm=norm, interpolation='nearest', zorder=1)
king_proj.boundary.plot(ax=ax, color='#22343a', linewidth=1.2, zorder=3)
# county extent with breathing room
minx,miny,maxx,maxy=king_proj.total_bounds
padx=(maxx-minx)*0.045; pady=(maxy-miny)*0.045
ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
ax.set_aspect('equal'); ax.set_axis_off()
# north arrow
ax.annotate('N', xy=(0.94,0.91), xytext=(0.94,0.80), xycoords='axes fraction', textcoords='axes fraction', ha='center', va='center', fontsize=12, fontweight='bold', color='#243940', arrowprops=dict(arrowstyle='-|>', lw=1.4, color='#243940'))
# scale bar 20 km, projected meters; placed at lower-left within map frame
sx=minx+0.075*(maxx-minx); sy=miny+0.085*(maxy-miny); sl=20000
ax.plot([sx,sx+sl],[sy,sy], color='white', linewidth=5, solid_capstyle='butt', zorder=5)
ax.plot([sx,sx+sl],[sy,sy], color='#26383d', linewidth=2.5, solid_capstyle='butt', zorder=6)
ax.text(sx+sl/2, sy+0.012*(maxy-miny), '20 km', ha='center', va='bottom', fontsize=9, color='#26383d', zorder=7, bbox=dict(facecolor='white', alpha=.75, edgecolor='none', pad=1.5))
fig.text(0.055,0.965,'KING COUNTY  |  LAND COVER',fontsize=20,fontweight='bold',color='#20353c',ha='left',va='top')
fig.text(0.055,0.932,'Washington  •  2024 requested map year  •  30 m categorical raster',fontsize=11,color='#52666b',ha='left',va='top')
fig.text(0.055,0.211,'NLCD-style class codes and labels; areas are raster pixel counts × 900 m², assigned by pixel center.',fontsize=9,color='#52666b',ha='left')
fig.text(0.055,0.191,'Year and category provenance are not embedded in the supplied raster; see map_check.md.',fontsize=9,color='#52666b',ha='left')
handles=[Patch(facecolor=colors[i],edgecolor='none',label=f'{codes[i]}  {labels[i]}') for i in range(len(codes))]
fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.51,.025),ncol=4,frameon=False,fontsize=8.3,columnspacing=1.5,handlelength=1.2,handletextpad=.55,labelspacing=.55)
fig.savefig(os.path.join(W,'king_landcover_map.png'),dpi=180,facecolor=fig.get_facecolor())
plt.close(fig)
print('map created',os.path.getsize(os.path.join(W,'king_landcover_map.png')),'csv',os.path.getsize(csvpath),'stride',stride)
