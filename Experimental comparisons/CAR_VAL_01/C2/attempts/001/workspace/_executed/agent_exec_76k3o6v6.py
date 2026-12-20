import os
from pathlib import Path
import numpy as np, geopandas as gpd, rasterio, matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from rasterio.features import geometry_window, geometry_mask
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
classes=[(11,'Open Water','#466b9f'),(12,'Perennial Ice/Snow','#d1def8'),(21,'Developed, Open Space','#dec5c5'),(22,'Developed, Low Intensity','#d99282'),(23,'Developed, Medium Intensity','#eb0000'),(24,'Developed, High Intensity','#ab0000'),(31,'Barren Land (Rock/Sand/Clay)','#b3ac9f'),(41,'Deciduous Forest','#68ab5f'),(42,'Evergreen Forest','#1c5f2c'),(43,'Mixed Forest','#b5c58b'),(52,'Shrub/Scrub','#ccba7c'),(71,'Grassland/Herbaceous','#e2e3a5'),(81,'Pasture/Hay','#dcd939'),(82,'Cultivated Crops','#ab6c28'),(90,'Woody Wetlands','#b8d9eb'),(95,'Emergent Herbaceous Wetlands','#6c9fb8')]
g=gpd.read_file(root/'counties.geojson'); king=g[(g.GEOID.astype(str).str.zfill(5)=='53033')&(g.NAME=='King')]
with rasterio.open(root/'landcover_wa.tif') as ds:
 geom=king.to_crs(ds.crs).geometry.iloc[0]; win=geometry_window(ds,[geom.__geo_interface__]); transform=ds.window_transform(win); a=ds.read(1,window=win)
 inc=geometry_mask([geom.__geo_interface__],out_shape=a.shape,transform=transform,invert=True); valid=inc&(ds.read_masks(1,window=win)>0); show=np.ma.masked_where(~valid,a)
 left=transform.c; top=transform.f; right=left+a.shape[1]*transform.a; bottom=top+a.shape[0]*transform.e
 cmap=ListedColormap([c for _,_,c in classes]); cmap.set_bad('#e5e5e5')
 codes=[x[0] for x in classes]; boundaries=[codes[0]-.5]+[(a+b)/2 for a,b in zip(codes[:-1],codes[1:])]+[codes[-1]+.5]
 norm=BoundaryNorm(boundaries,cmap.N)
 fig=plt.figure(figsize=(11,12),facecolor='white'); ax=fig.add_axes([.06,.24,.88,.70])
 ax.imshow(show,cmap=cmap,norm=norm,extent=(left,right,bottom,top),interpolation='nearest',origin='upper',zorder=1)
 king.to_crs(ds.crs).boundary.plot(ax=ax,color='#252525',linewidth=.8,zorder=3); ax.set_aspect('equal'); ax.set_axis_off()
 ax.set_title('2024 Land Cover | King County, Washington',fontsize=18,weight='bold',loc='left',pad=14)
 ax.text(0,1.005,'30 m raster cells • areas estimated from cell counts • source year not encoded in raster metadata',transform=ax.transAxes,fontsize=9,color='#444',va='bottom')
 ax.annotate('N',xy=(.95,.92),xytext=(.95,.83),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=11,weight='bold',arrowprops=dict(arrowstyle='-|>',lw=1.4,color='#222'))
 x0,x1=ax.get_xlim(); y0,y1=ax.get_ylim(); xs=x0+(x1-x0)*.07; ys=y0+(y1-y0)*.06
 ax.plot([xs,xs+20000],[ys,ys],color='black',lw=3,solid_capstyle='butt',zorder=4)
 ax.plot([xs,xs],[ys-1800,ys+1800],color='black',lw=1,zorder=4); ax.plot([xs+20000,xs+20000],[ys-1800,ys+1800],color='black',lw=1,zorder=4)
 ax.text(xs+10000,ys+(y1-y0)*.012,'20 km',ha='center',va='bottom',fontsize=9)
 handles=[Patch(facecolor=color,edgecolor='#555',label=f'{code}  {label}') for code,label,color in classes]
 fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.045),ncol=2,frameon=False,fontsize=9,columnspacing=1.8,handlelength=1.1,handleheight=.9)
 fig.text(.06,.018,'Categories are standard NLCD-style code labels, assigned by code; the supplied raster has no embedded legend or date. See map_check.md.',fontsize=8.5,color='#444')
 fig.savefig(ws/'king_landcover_map.png',dpi=180,bbox_inches='tight',facecolor='white'); plt.close(fig)
 print('Rendered with strictly increasing midpoint boundaries:',boundaries)
