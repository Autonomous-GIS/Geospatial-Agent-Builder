import os,glob
import numpy as np, rasterio, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
f4=glob.glob(D+'/*idw_4*.tif')[0];f8=glob.glob(D+'/*idw_8*.tif')[0]
with rasterio.open(f4) as a, rasterio.open(f8) as b:
 x=a.read(1);y=b.read(1);valid=(x!=a.nodata)
 ext=[a.bounds.left,a.bounds.right,a.bounds.bottom,a.bounds.top]
 g=gpd.read_file(glob.glob(D+'/*.gpkg')[0]).to_crs(a.crs)
 fig,axs=plt.subplots(1,3,figsize=(15,5),constrained_layout=True)
 for ax,z,title in zip(axs[:2],[x,y],['IDW: 4 nearest monitors','IDW: 8 nearest monitors']):
  im=ax.imshow(np.where(valid,z,np.nan),extent=ext,origin='upper',cmap='viridis',vmin=3.5,vmax=10.5)
  g.plot(ax=ax,markersize=8,facecolor='none',edgecolor='white',linewidth=.45)
  ax.set_title(title);ax.set_xlabel('EPSG:5070 easting (m)');ax.set_ylabel('northing (m)'); fig.colorbar(im,ax=ax,label='PM2.5 (µg/m³)')
 d=np.where(valid,y-x,np.nan)
 im=axs[2].imshow(d,extent=ext,origin='upper',cmap='RdBu_r',norm=TwoSlopeNorm(vmin=-1.5,vcenter=0,vmax=1.5))
 g.plot(ax=axs[2],markersize=8,facecolor='none',edgecolor='black',linewidth=.4)
 axs[2].set_title('Change: 8-neighbor minus 4-neighbor');axs[2].set_xlabel('EPSG:5070 easting (m)');axs[2].set_ylabel('northing (m)');fig.colorbar(im,ax=axs[2],label='Δ PM2.5 (µg/m³)')
 out=W+'/idw_4_vs_8_comparison.png';fig.savefig(out,dpi=180); print(out)