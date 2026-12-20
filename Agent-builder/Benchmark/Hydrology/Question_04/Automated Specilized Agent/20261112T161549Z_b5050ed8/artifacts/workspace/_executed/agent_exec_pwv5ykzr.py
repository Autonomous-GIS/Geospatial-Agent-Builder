import os,rasterio,numpy as np,pyproj
ws=os.environ['AGENT_WORKSPACE']; pxy=pyproj.Transformer.from_crs(4326,26918,always_xy=True).transform(-76.277181,40.050097)
with rasterio.open(ws+'/dem_accumulation.tif') as d:
 a=d.read(1); r,c=d.index(*pxy)
 for rad in [10,50,100,200,500,1000]:
  s=a[r-rad:r+rad+1,c-rad:c+rad+1]
  pos=np.unravel_index(np.argmax(s),s.shape); neg=np.unravel_index(np.argmin(s),s.shape)
  print(rad,'pos max',s[pos], 'neg min',s[neg], 'n abs>10k',int((np.abs(s)>10000).sum()))
  for v,rc in [(s[pos],pos),(s[neg],neg)]:
   rr=r-rad+rc[0];cc=c-rad+rc[1];x,y=d.xy(rr,cc); dist=((x-pxy[0])**2+(y-pxy[1])**2)**.5; print(' ',v,'dist',round(dist,1),'xy',round(x),round(y))
 with rasterio.open(ws+'/dem_basin.tif') as b:
  mask=b.read(1)==1
  coords=np.argwhere(mask); print('basin true positions',coords.min(0),coords.max(0),'count',len(coords));
  print('basin point index in mask?',mask[r,c])
  # print map local aggregation values every maybe grid
