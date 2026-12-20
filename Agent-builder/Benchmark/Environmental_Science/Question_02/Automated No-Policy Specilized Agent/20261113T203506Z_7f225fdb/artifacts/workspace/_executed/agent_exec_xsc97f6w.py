import os
from pathlib import Path
import rasterio, numpy as np, matplotlib.pyplot as plt, fiona
from rasterio.warp import transform
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
with rasterio.open(D/'epa_2024_idw_4_neighbors.tif') as s:
 a=s.read(1,masked=True); ext=[s.bounds.left,s.bounds.right,s.bounds.bottom,s.bounds.top]
with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as s: b=s.read(1,masked=True)
d=b-a
with fiona.open(D/'epa_2024_training_sites.gpkg') as src:
 coords=[(f['geometry']['coordinates'][0],f['geometry']['coordinates'][1]) for f in src]
lon,lat=zip(*coords); X,Y=transform('EPSG:4326','EPSG:5070',list(lon),list(lat))
fig,axs=plt.subplots(1,3,figsize=(15,5),constrained_layout=True)
for ax,data,title,cmap,vmin,vmax in [(axs[0],a,'IDW, 4 neighbors','viridis',3.8,10.2),(axs[1],b,'IDW, 8 neighbors','viridis',3.8,10.2),(axs[2],d,'8 minus 4 neighbors','RdBu_r',-0.8,.8)]:
 im=ax.imshow(data,extent=ext,origin='upper',cmap=cmap,vmin=vmin,vmax=vmax)
 ax.scatter(X,Y,s=5,c='black',alpha=.45,linewidths=0)
 ax.set_title(title);ax.set_aspect('equal');ax.set_xticks([]);ax.set_yticks([])
 fig.colorbar(im,ax=ax,shrink=.76,label='µg/m³' if ax!=axs[2] else 'µg/m³ change')
fig.suptitle('2024 annual PM₂.₅ IDW surfaces (black dots: 69 training monitors)',fontsize=14)
out=W/'idw_4_vs_8_comparison.png';fig.savefig(out,dpi=180);print(out)