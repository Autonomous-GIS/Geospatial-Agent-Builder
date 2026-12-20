import os, numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import Point
from scipy.stats import spearmanr, pearsonr
from sklearn.neighbors import KernelDensity
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from rasterio.crs import CRS
import rasterio
from pyproj import Transformer

indir=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
os.makedirs(out,exist_ok=True)
# Select Harris County and all counties sharing a boundary with it, in Texas.
cty=gpd.read_file(os.path.join(indir,'counties.geojson'))
harris=cty[(cty['STATEFP'].astype(str).str.zfill(2)=='48') & (cty['NAME']=='Harris')]
if len(harris)!=1: raise ValueError(f'Expected one Harris County, found {len(harris)}')
proj='EPSG:26915'  # NAD83 / UTM zone 15N, metres; appropriate local projected CRS.
ctyp=cty.to_crs(proj); hgeom=ctyp.loc[harris.index].geometry.iloc[0]
# Touches includes neighboring counties sharing border; exclude any other state.
sel=(ctyp['STATEFP'].astype(str).str.zfill(2)=='48') & ctyp.geometry.intersects(hgeom)
region=ctyp.loc[sel].copy()
region_geom=region.geometry.union_all()
# CSV positions; preserve each record (no deduplication/status filter).
df=pd.read_csv(os.path.join(indir,'hospitals.csv'))
valid=(df['state'].eq('TX') & df['longitude'].between(-180,180) & df['latitude'].between(-90,90) & df['longitude'].notna() & df['latitude'].notna())
df=df.loc[valid].copy()
pts=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs='EPSG:4326').to_crs(proj)
within=pts.geometry.map(region_geom.covers)
pts=pts.loc[within].copy()
if len(pts)<2: raise ValueError('Too few local records')
# Uniform county-region observation/mapping window; map pixel centers within union.
res=1000.0
minx,miny,maxx,maxy=region_geom.bounds
width=int(np.ceil((maxx-minx)/res)); height=int(np.ceil((maxy-miny)/res))
transform=from_origin(minx,maxy,res,res)
xs=minx+(np.arange(width)+0.5)*res
yys=maxy-(np.arange(height)+0.5)*res
xx,yy=np.meshgrid(xs,yys)
coords=np.column_stack([xx.ravel(), yy.ravel()])
xy=np.column_stack([pts.geometry.x,pts.geometry.y])
inside=geometry_mask([region_geom.__geo_interface__],out_shape=(height,width),transform=transform,invert=True,all_touched=False)
if not inside.any(): raise ValueError('No raster cells in study area')
vals={}
for bw_km in [5,15]:
    kde=KernelDensity(kernel='gaussian',bandwidth=bw_km*1000,atol=0,rtol=0,algorithm='auto')
    kde.fit(xy)
    dens=np.exp(kde.score_samples(coords)).reshape(height,width)*1e6 # records / km^2
    vals[bw_km]=dens
# statistics on in-region pixel centers
summ=[]
for bw,dens in vals.items():
    v=dens[inside]
    ix=np.argmax(np.where(inside,dens,-np.inf)); rr,cc=np.unravel_index(ix,dens.shape)
    peakx=minx+(cc+.5)*res; peaky=maxy-(rr+.5)*res
    ll=Transformer.from_crs(proj,'EPSG:4326',always_xy=True).transform(peakx,peaky)
    topcut=np.quantile(v,.90); top=dens[inside & (dens>=topcut)]
    summ.append({'bandwidth_km':bw,'n_records':len(pts),'raster_cell_m':int(res),
                 'mean_intensity_records_km2':float(v.mean()),'median_intensity_records_km2':float(np.median(v)),
                 'max_intensity_records_km2':float(v.max()),
                 'integrated_intensity_records_in_region':float(v.sum()*res*res/1e6),
                 'top_decile_threshold_records_km2':float(topcut),'top_decile_mean_records_km2':float(top.mean()),
                 'peak_x_26915_m':float(peakx),'peak_y_26915_m':float(peaky),
                 'peak_longitude':float(ll[0]),'peak_latitude':float(ll[1]),
                 'top_decile_area_km2':float(len(top)*res*res/1e6)})
# Cross-scale sensitivity on same valid cells; top 10% among cells.
a=vals[5][inside]; b=vals[15][inside]
cut_a=np.quantile(a,.9); cut_b=np.quantile(b,.9)
top_a=a>=cut_a; top_b=b>=cut_b
corr=float(np.corrcoef(a,b)[0,1]); rho=float(spearmanr(a,b).statistic)
overlap=float((top_a & top_b).sum()/((top_a | top_b).sum()))
# distance between peak pixel centers
pa=summ[0]; pb=summ[1]; peak_dist=float(np.hypot(pa['peak_x_26915_m']-pb['peak_x_26915_m'],pa['peak_y_26915_m']-pb['peak_y_26915_m'])/1000)
for s in summ:
    s.update({'cross_scale_pearson_r':corr,'cross_scale_spearman_rho':rho,'top_decile_jaccard_overlap':overlap,'peak_location_shift_km':peak_dist})
outcsv=os.path.join(out,'scale_sensitivity.csv'); pd.DataFrame(summ).to_csv(outcsv,index=False)
# Two-band geotiff; outside the union of selected counties is NoData.
tif=os.path.join(out,'harris_hospital_intensity.tif')
with rasterio.open(tif,'w',driver='GTiff',height=height,width=width,count=2,dtype='float32',crs=proj,transform=transform,nodata=-9999.,compress='deflate',predictor=3) as dst:
    for band,bw in enumerate([5,15],start=1):
        ar=vals[bw].astype('float32'); ar[~inside]=-9999.
        dst.write(ar,band); dst.set_band_description(band,f'Gaussian KDE, bandwidth {bw} km; recorded hospital locations per km^2')
    dst.update_tags(study_area='Harris County, Texas, and Texas counties sharing a boundary with Harris County',
                    source='Input hospitals.csv; TX records with coordinates covered by selected county union',
                    bandwidths_km='5,15',cell_size_m='1000',crs_note='NAD83 / UTM zone 15N (EPSG:26915)',
                    intensity_units='recorded hospital records per square kilometre')
# summary print
print('region counties:',region[['NAME','GEOID']].sort_values('NAME').to_dict('records'))
print('region area km2',region_geom.area/1e6,'hospital records in region',len(pts),'open/closed',pts.status.value_counts(dropna=False).to_dict())
print('raster shape',height,width,'valid centers',int(inside.sum()),'CRS',proj)
print(pd.DataFrame(summ).to_string(index=False))
print('files',os.path.getsize(tif),os.path.getsize(outcsv))