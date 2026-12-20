import os,csv,json
from pathlib import Path
import numpy as np, geopandas as gpd, rasterio, matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from rasterio.features import geometry_window, geometry_mask
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
classes=[
(11,'Open Water','#466b9f'),(12,'Perennial Ice/Snow','#d1def8'),(21,'Developed, Open Space','#dec5c5'),(22,'Developed, Low Intensity','#d99282'),(23,'Developed, Medium Intensity','#eb0000'),(24,'Developed, High Intensity','#ab0000'),(31,'Barren Land (Rock/Sand/Clay)','#b3ac9f'),(41,'Deciduous Forest','#68ab5f'),(42,'Evergreen Forest','#1c5f2c'),(43,'Mixed Forest','#b5c58b'),(52,'Shrub/Scrub','#ccba7c'),(71,'Grassland/Herbaceous','#e2e3a5'),(81,'Pasture/Hay','#dcd939'),(82,'Cultivated Crops','#ab6c28'),(90,'Woody Wetlands','#b8d9eb'),(95,'Emergent Herbaceous Wetlands','#6c9fb8')]
gdf=gpd.read_file(root/'counties.geojson')
king=gdf[(gdf.GEOID.astype(str).str.zfill(5)=='53033') & (gdf.NAME=='King')].copy()
with rasterio.open(root/'landcover_wa.tif') as ds:
    geom=king.to_crs(ds.crs).geometry.iloc[0]
    win=geometry_window(ds,[geom.__geo_interface__])
    trans=ds.window_transform(win)
    arr=ds.read(1,window=win)
    included=geometry_mask([geom.__geo_interface__],out_shape=arr.shape,transform=trans,invert=True,all_touched=False)
    validmask=ds.read_masks(1,window=win)>0
    valid=included & validmask
    values=arr[valid]
    pix_area=abs(ds.transform.a*ds.transform.e-ds.transform.b*ds.transform.d)
    px,cts=np.unique(values,return_counts=True); countmap=dict(zip(px.astype(int),cts.astype(int)))
    total=int(valid.sum()); nodata=int((included&~validmask).sum())
    # masked map array; outside county transparent
    show=np.ma.masked_where(~included | ~validmask,arr)
    raster_crs=ds.crs.to_string(); res=(ds.transform.a, ds.transform.e); nodata_val=ds.nodata
    raster_tags=ds.tags(); bounds=(ds.bounds.left,ds.bounds.bottom,ds.bounds.right,ds.bounds.top)
# CSV
csvpath=ws/'king_landcover_areas.csv'
with csvpath.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(['class_code','category','pixel_count','area_sq_km','area_acres','percent_of_valid_raster_area'])
    for code,label,color in classes:
        n=countmap.get(code,0); area=n*pix_area/1e6
        w.writerow([code,label,n,f'{area:.6f}',f'{area*247.105381:.3f}',f'{100*n/total:.6f}'])
    w.writerow(['','TOTAL valid land-cover cells',total,f'{total*pix_area/1e6:.6f}',f'{total*pix_area/1e6*247.105381:.3f}','100.000000'])
# map
colors=[x[2] for x in classes]; cmap=ListedColormap(colors); cmap.set_bad('#e5e5e5')
bounds_cls=[x[0]-.5 for x in classes]+[classes[-1][0]+.5]
norm=BoundaryNorm(bounds_cls,len(colors))
fig=plt.figure(figsize=(11,12),facecolor='white')
ax=fig.add_axes([0.06,0.24,0.88,0.70])
left=trans.c; top=trans.f; right=left+arr.shape[1]*trans.a; bottom=top+arr.shape[0]*trans.e
ax.imshow(show,cmap=cmap,norm=norm,extent=(left,right,bottom,top),interpolation='nearest',origin='upper',zorder=1)
king.to_crs(raster_crs).boundary.plot(ax=ax,color='#252525',linewidth=0.8,zorder=3)
ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('2024 Land Cover | King County, Washington',fontsize=18,weight='bold',loc='left',pad=14)
ax.text(0,1.005,'30 m raster cells • areas estimated from cell counts • source year not encoded in raster metadata',transform=ax.transAxes,fontsize=9,color='#444',va='bottom')
# north arrow
ax.annotate('N',xy=(0.95,0.92),xytext=(0.95,0.83),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=11,weight='bold',arrowprops=dict(arrowstyle='-|>',lw=1.4,color='#222'))
# scale 20 km in projected m
x0,x1=ax.get_xlim(); y0,y1=ax.get_ylim(); xstart=x0+(x1-x0)*.07; ystart=y0+(y1-y0)*.06
ax.plot([xstart,xstart+20000],[ystart,ystart],color='black',lw=3,solid_capstyle='butt',zorder=4)
ax.plot([xstart,xstart],[ystart-1800,ystart+1800],color='black',lw=1,zorder=4)
ax.plot([xstart+20000,xstart+20000],[ystart-1800,ystart+1800],color='black',lw=1,zorder=4)
ax.text(xstart+10000,ystart+(y1-y0)*.012,'20 km',ha='center',va='bottom',fontsize=9,color='black')
patches=[Patch(facecolor=c,edgecolor='#555',label=f'{code}  {label}') for code,label,c in classes]
fig.legend(handles=patches,loc='lower center',bbox_to_anchor=(.5,.045),ncol=2,frameon=False,fontsize=9,columnspacing=1.8,handlelength=1.1,handleheight=.9)
fig.text(.06,.018,'Categories are standard NLCD-style code labels, assigned by code; the supplied raster has no embedded legend or date. See map_check.md.',fontsize=8.5,color='#444')
fig.savefig(ws/'king_landcover_map.png',dpi=180,bbox_inches='tight',facecolor='white')
plt.close(fig)
# diagnostics
area_proj=king.to_crs(raster_crs).geometry.area.iloc[0]/1e6
census_km2=float(king.CENSUSAREA.iloc[0])*2.589988110336
summary={'valid_cells':total,'nodata_inside':nodata,'pixel_area_m2':pix_area,'raster_area_sq_km':total*pix_area/1e6,'projected_polygon_area_sq_km':area_proj,'censusarea_sq_km':census_km2,'codes_found':{str(k):v for k,v in countmap.items()},'map_png':str(ws/'king_landcover_map.png'),'csv':str(csvpath)}
print(json.dumps(summary,indent=2))
