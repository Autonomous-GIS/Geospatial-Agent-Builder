p='/tmp/gis_run_9hy5xyt4/workspace/harris_hospital_intensity.tif'
# Recompute from the same inputs and exact specified workflow; KDE normalized probability density -> multiply by n for event intensity.
import os, numpy as np, pandas as pd, geopandas as gpd, rasterio
from sklearn.neighbors import KernelDensity
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from pyproj import Transformer
from scipy.stats import spearmanr
indir=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
cty=gpd.read_file(os.path.join(indir,'counties.geojson')); h=cty[(cty.STATEFP.astype(str).str.zfill(2)=='48')&(cty.NAME=='Harris')]
pr='EPSG:26915'; cp=cty.to_crs(pr); hg=cp.loc[h.index].geometry.iloc[0]
region=cp[(cp.STATEFP.astype(str).str.zfill(2)=='48')&cp.geometry.intersects(hg)]; rg=region.geometry.union_all()
df=pd.read_csv(os.path.join(indir,'hospitals.csv')); df=df[df.state.eq('TX')&df.longitude.between(-180,180)&df.latitude.between(-90,90)&df.longitude.notna()&df.latitude.notna()]
pts=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs=4326).to_crs(pr); pts=pts.loc[pts.geometry.map(rg.covers)]
xy=np.c_[pts.geometry.x,pts.geometry.y]; res=1000.; minx,miny,maxx,maxy=rg.bounds; w=int(np.ceil((maxx-minx)/res)); ht=int(np.ceil((maxy-miny)/res)); tr=from_origin(minx,maxy,res,res)
xs=minx+(np.arange(w)+.5)*res; ys=maxy-(np.arange(ht)+.5)*res; xx,yy=np.meshgrid(xs,ys); coordinates=np.c_[xx.ravel(),yy.ravel()]
mask=geometry_mask([rg.__geo_interface__],out_shape=(ht,w),transform=tr,invert=True)
values={}
for bw in [5,15]:
 kde=KernelDensity(kernel='gaussian',bandwidth=bw*1000).fit(xy)
 values[bw]=np.exp(kde.score_samples(coordinates)).reshape(ht,w)*len(xy)*1e6
summ=[]
transformer=Transformer.from_crs(pr,4326,always_xy=True)
for bw in [5,15]:
 d=values[bw]; v=d[mask]; rr,cc=np.unravel_index(np.argmax(np.where(mask,d,-np.inf)),d.shape); px=minx+(cc+.5)*res; py=maxy-(rr+.5)*res; lon,lat=transformer.transform(px,py)
 cut=np.quantile(v,.9); top=d[mask & (d>=cut)]
 summ.append(dict(bandwidth_km=bw,n_records=len(pts),raster_cell_m=1000,mean_intensity_records_km2=v.mean(),median_intensity_records_km2=np.median(v),max_intensity_records_km2=v.max(),integrated_intensity_records_in_region=v.sum(),top_decile_threshold_records_km2=cut,top_decile_mean_records_km2=top.mean(),peak_x_26915_m=px,peak_y_26915_m=py,peak_longitude=lon,peak_latitude=lat,top_decile_area_km2=len(top),))
a=values[5][mask]; b=values[15][mask]; cuta=np.quantile(a,.9);cutb=np.quantile(b,.9); jac=np.sum((a>=cuta)&(b>=cutb))/np.sum((a>=cuta)|(b>=cutb)); corr=np.corrcoef(a,b)[0,1]; rho=spearmanr(a,b).statistic
shift=np.hypot(summ[0]['peak_x_26915_m']-summ[1]['peak_x_26915_m'],summ[0]['peak_y_26915_m']-summ[1]['peak_y_26915_m'])/1000
for s in summ: s.update(cross_scale_pearson_r=corr,cross_scale_spearman_rho=rho,top_decile_jaccard_overlap=jac,peak_location_shift_km=shift)
pd.DataFrame(summ).to_csv(os.path.join(out,'scale_sensitivity.csv'),index=False)
tif=os.path.join(out,'harris_hospital_intensity.tif')
with rasterio.open(tif,'w',driver='GTiff',height=ht,width=w,count=2,dtype='float32',crs=pr,transform=tr,nodata=-9999,compress='deflate',predictor=3) as dst:
 for i,bw in enumerate([5,15],1):
  ar=values[bw].astype('float32'); ar[~mask]=-9999; dst.write(ar,i); dst.set_band_description(i,f'Gaussian KDE, bandwidth {bw} km; recorded hospital locations per km^2')
 dst.update_tags(study_area='Harris County, Texas, and Texas counties sharing a boundary with Harris County',source='Input hospitals.csv; TX records with coordinates covered by selected county union',bandwidths_km='5,15',cell_size_m='1000',crs_note='NAD83 / UTM zone 15N (EPSG:26915)',intensity_units='recorded hospital records per square kilometre')
print(pd.DataFrame(summ).to_string(index=False)); print('n, statuses',len(pts),pts.status.value_counts(dropna=False).to_dict())