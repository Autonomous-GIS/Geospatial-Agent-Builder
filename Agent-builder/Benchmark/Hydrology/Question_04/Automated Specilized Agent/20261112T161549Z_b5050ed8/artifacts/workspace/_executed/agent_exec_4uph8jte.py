import os,rasterio,numpy as np,matplotlib.pyplot as plt,geopandas as gpd
from rasterio.plot import show
ws=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR']
with rasterio.open(ws+'/dem_accumulation.tif') as d:
 a=d.read(1); tr=d.transform
 p=gpd.read_file(base+'/conestoga_outlet.gpkg').to_crs(d.crs).geometry.iloc[0]
 # 10 km square around outlet
 row,col=d.index(p.x,p.y); rad=550
 aa=a[row-rad:row+rad,col-rad:col+rad]
 west,north=tr*(col-rad,row-rad); east,south=tr*(col+rad,row+rad)
 ext=[west,east,south,north]
 fig,ax=plt.subplots(figsize=(9,8))
 ax.imshow(np.where(aa>10000,np.log10(aa),np.nan),extent=ext,origin='upper',cmap='Blues',vmin=4,vmax=7)
 ax.scatter(p.x,p.y,c='red',marker='x',s=100,label='provided outlet')
 x=gpd.read_file(base+'/watershed_boundary_a.gpkg').to_crs(d.crs)
 x.boundary.plot(ax=ax,color='orange',lw=.6,alpha=.6)
 ax.set_title('GRASS SFD accumulation >10,000 cells (local 11 km window)');ax.legend();ax.set_aspect('equal');fig.savefig(ws+'/outlet_accumulation_check.png',dpi=160,bbox_inches='tight');plt.close(fig)
 print('saved',ws+'/outlet_accumulation_check.png','point pixel',row,col,'local window shape',aa.shape)
