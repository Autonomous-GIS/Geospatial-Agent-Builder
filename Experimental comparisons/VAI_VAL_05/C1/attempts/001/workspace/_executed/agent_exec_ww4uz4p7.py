import geopandas as gpd, pandas as pd, numpy as np, rasterio, os
from shapely.geometry import Point
from rasterio.mask import mask
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
tr=gpd.read_file(D/'tracts_wa.gpkg').to_crs('EPSG:5070'); tr['GEOID']=tr.GEOID.astype(str)
tr=tr[tr.GEOID.str.startswith('53033')].copy()
acs=pd.read_csv(D/'acs_wa.csv',dtype={'GEOID':str}); acs=acs[acs.GEOID.str.startswith('53033')].copy()
tr=tr.merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
print('tracts',len(tr),'missing',tr.total_population_est.isna().sum(),'pop',tr.total_population_est.sum(),'populated', (tr.total_population_est>0).sum())
pm=pd.read_csv(D/'pm25_daily.csv',parse_dates=['date_local']); k=pm[(pm.state_fips==53)&(pm.county_fips==33)&(pm.date_local.dt.year==2024)]
sites=k.groupby(['site_num','latitude','longitude'],as_index=False).agg(records=('date_local','size'),days=('date_local','nunique'))
sg=gpd.GeoDataFrame(sites,geometry=gpd.points_from_xy(sites.longitude,sites.latitude),crs=4326).to_crs(5070)
# polygon site containment
print('sites',sg[['site_num','latitude','longitude','records','days']].to_string(index=False))
print('within tract')
print(gpd.sjoin(sg,tr[['GEOID','total_population_est','geometry']],predicate='within',how='left')[['site_num','GEOID','total_population_est']].to_string(index=False))
# centroid distances and min polygon distances
cent=tr.geometry.centroid
coords=np.array([(p.x,p.y) for p in sg.geometry])
cxy=np.array([(p.x,p.y) for p in cent]); dist=np.sqrt(((cxy[:,None,:]-coords[None,:,:])**2).sum(axis=2))/1000
tr['nearest_site_centroid_km']=dist.min(axis=1); tr['nearest_site']=sites.site_num.values[dist.argmin(axis=1)]
# raster stats via reproject geometry projection is raster
with rasterio.open(D/'landcover_wa.tif') as r:
 print('raster crs',r.crs)
 # tract projected convert raster crs
 tx=tr.to_crs(r.crs)
 dev_codes=[21,22,23,24]
 counts=[]
 for geom in tx.geometry:
  arr, trans=mask(r,[geom],crop=True,filled=False,all_touched=False)
  a=arr[0].compressed()
  counts.append((len(a),int(np.isin(a,dev_codes).sum())))
 tr['lc_npixels']=[x[0] for x in counts]; tr['lc_developed_pixels']=[x[1] for x in counts]
 tr['developed_pct']=tr.lc_developed_pixels/tr.lc_npixels*100
 # point sample values
 samp=[v[0] for v in r.sample([(p.x,p.y) for p in sg.to_crs(r.crs).geometry])]
 print('site raster',list(zip(sites.site_num,samp)))
pop=tr.total_population_est.fillna(0)
print('centroid distance weighted',pd.Series(tr.nearest_site_centroid_km).describe(percentiles=[.5,.9]).to_dict())
for km in [5,10,20,30,50]:
 ix=tr.nearest_site_centroid_km<=km
 print(km,'tracts',ix.sum(),'pop',pop[ix].sum(),'pctpop',pop[ix].sum()/pop.sum()*100)
print('centroid distance popweighted median',tr.loc[np.repeat(False,len(tr))].shape)
order=np.argsort(tr.nearest_site_centroid_km.values); cum=np.cumsum(pop.values[order]); print('pop weighted nearest dist quantiles',[(q,tr.nearest_site_centroid_km.values[order[np.searchsorted(cum,q*pop.sum())]]) for q in [.5,.9,.95]])
print('develop pixels total',tr.lc_developed_pixels.sum(),tr.lc_npixels.sum(),tr.lc_developed_pixels.sum()/tr.lc_npixels.sum()*100)
print('tract develop descriptive',tr.developed_pct.describe(percentiles=[.5,.9]).to_dict())
print('population weighted tract dev pct',np.average(tr.developed_pct,weights=pop))
print('tracts monitor-containing count + population',gpd.sjoin(sg,tr[['GEOID','total_population_est','geometry']],predicate='within',how='left'))
print('nearest site d pop weighted avg',np.average(tr.nearest_site_centroid_km,weights=pop))