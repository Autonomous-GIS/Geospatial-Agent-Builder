import os,rasterio,numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
from rasterio.windows import from_bounds
from matplotlib.colors import ListedColormap,BoundaryNorm
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); ext=(-2025495.9,2899357,-1837924.6,3063676.5); lookup={11:0,12:0,21:1,22:1,23:1,24:1,31:2,52:2,71:2,41:3,42:3,43:3,81:4,82:4,90:5,95:5}; colors=['#5a9fc5','#d73027','#d6c98e','#25854a','#e8a948','#68b8a5']
with rasterio.open(D/'landcover_wa.tif') as r:
 w=from_bounds(*ext,transform=r.transform).round_offsets().round_lengths(); h=2200;ww=2600;raw=r.read(1,window=w,out_shape=(h,ww),resampling=rasterio.enums.Resampling.nearest); re=rasterio.windows.bounds(w,r.transform)
g=np.full(raw.shape,-1,dtype=np.int8)
for code,idx in lookup.items():g[raw==code]=idx
m=np.ma.masked_less(g,0); cmap=ListedColormap(colors);cmap.set_bad('white');norm=BoundaryNorm(np.arange(-.5,6.5,1),6)
fig,ax=plt.subplots(figsize=(10.5,8.2),constrained_layout=True); ax.imshow(m,extent=re,origin='upper',interpolation='nearest',cmap=cmap,norm=norm);ax.set_xlim(ext[0],ext[2]);ax.set_ylim(ext[1],ext[3]); fig.canvas.draw()
t=Transformer.from_crs(4326,5070,always_xy=True); x,y=t.transform(-122.319722,47.597222);xp,yp=ax.transData.transform((x,y));print('artist xy',x,y,'pixel',xp,yp,'figsize px',fig.canvas.get_width_height(),'group',g[746,806], 'raw',raw[746,806]);
arr=np.asarray(fig.canvas.buffer_rgba()); row=int(arr.shape[0]-yp); col=int(xp); print('sample png',arr[row,col,:], 'around colors')
u,c=np.unique(arr[row-10:row+10,col-10:col+10,:3].reshape(-1,3),axis=0,return_counts=True);print(sorted(zip(c.tolist(),u.tolist()),reverse=True)[:10])
