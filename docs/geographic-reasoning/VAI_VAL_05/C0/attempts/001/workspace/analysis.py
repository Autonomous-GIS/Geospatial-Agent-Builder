#!/usr/bin/env python3
"""Quantify the geography of 2024 King County PM2.5 monitors."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import mapping
from shapely.ops import unary_union
from scipy.spatial.distance import cdist
DATA=Path(os.environ['AGENT_DATA_DIR']); OUT=Path(os.environ['AGENT_WORKSPACE']); OUT.mkdir(parents=True,exist_ok=True)
STATE='53'; COUNTY='033'; PROJECTED='EPSG:5070'; RADII_KM=(1,5,10); DEVELOPED={21,22,23,24}
tracts=gpd.read_file(DATA/'tracts_wa.gpkg')
tracts=tracts[(tracts.STATEFP.astype(str).str.zfill(2)==STATE)&(tracts.COUNTYFP.astype(str).str.zfill(3)==COUNTY)].copy()
acs=pd.read_csv(DATA/'acs_wa.csv',dtype={'GEOID':str}); acs['GEOID']=acs.GEOID.astype(str).str.zfill(11); tracts['GEOID']=tracts.GEOID.astype(str).str.zfill(11)
tracts=tracts.merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
tracts['total_population_est']=pd.to_numeric(tracts.total_population_est,errors='coerce').fillna(0).clip(lower=0)
tracts=tracts.to_crs(PROJECTED); county_geom=unary_union(tracts.geometry)
tract_pts=tracts.geometry.centroid
pm=pd.read_csv(DATA/'pm25_daily.csv',usecols=['state_fips','county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','observation_count','sample_duration'])
pm['date_local']=pd.to_datetime(pm.date_local,errors='coerce')
pm=pm[(pm.date_local.dt.year==2024)&(pm.state_fips==53)&(pm.county_fips==33)].copy()
pm['pm25_daily_mean']=pd.to_numeric(pm.pm25_daily_mean,errors='coerce')
keys=['site_num','latitude','longitude']; sites=pm[keys].drop_duplicates().sort_values('site_num').reset_index(drop=True)
if sites.empty: raise RuntimeError('No 2024 King County PM2.5 sites in supplied records.')
site_geo=gpd.GeoDataFrame(sites,geometry=gpd.points_from_xy(sites.longitude,sites.latitude),crs='EPSG:4326').to_crs(PROJECTED)
xy=np.column_stack([[p.x for p in site_geo.geometry],[p.y for p in site_geo.geometry]])
txy=np.column_stack([[p.x for p in tract_pts],[p.y for p in tract_pts]])
dist=cdist(txy,xy); nearest=dist.min(axis=1); pop=tracts.total_population_est.to_numpy(); total_pop=float(pop.sum())
records=[]
def add(metric,value,unit,method,note=''):
 records.append({'metric':metric,'value':value,'unit':unit,'method':method,'interpretation_or_caveat':note})
add('king_county_tracts',len(tracts),'tracts','Census tract polygons; King County FIPS 53033')
add('king_county_population_estimate_sum',total_pop,'people (ACS estimate)','Sum of matched tract ACS total_population_est','Estimate vintage is not specified in supplied file.')
add('monitoring_sites_2024',len(sites),'unique site locations','Unique site number and coordinate combinations in 2024 county daily records','Multiple POCs at one location counted once.')
add('site_poc_pairs_2024',len(pm[['site_num','poc','latitude','longitude']].drop_duplicates()),'site/POC combinations','Unique site, POC, and coordinates')
add('daily_records_2024',len(pm),'rows','pm25_daily.csv filtered to 2024 and FIPS 53/033','Rows need not be unique days or equally complete across sites.')
add('daily_site_days_2024',int(pm.groupby(keys).date_local.nunique().sum()),'site-days','Sum distinct observation dates by site','Dates with records; not a claim of full daily coverage.')
valid=pm.dropna(subset=['pm25_daily_mean']).groupby(keys).date_local.nunique()
add('valid_pm25_site_days_2024',int(valid.sum()),'site-days','Distinct dates with non-null daily mean, summed across sites')
site_means=pm.groupby(keys).pm25_daily_mean.mean()
for _, row in sites.iterrows():
    mask=(pm.site_num==row.site_num)&(pm.latitude==row.latitude)&(pm.longitude==row.longitude)
    label=str(int(row.site_num))
    add(f'site_{label}_latitude',float(row.latitude),'decimal degrees','Recorded site coordinate in pm25_daily.csv')
    add(f'site_{label}_longitude',float(row.longitude),'decimal degrees','Recorded site coordinate in pm25_daily.csv')
    add(f'site_{label}_valid_days',int(pm.loc[mask].dropna(subset=['pm25_daily_mean']).date_local.nunique()),'days','Distinct 2024 dates with non-null daily PM2.5 mean at this site')
    add(f'site_{label}_mean_pm25',float(pm.loc[mask,'pm25_daily_mean'].mean()),'micrograms/m^3','Mean 2024 daily mean for this physical site','Instrument-site descriptive value; not a resident exposure estimate.')
add('mean_of_daily_pm25_by_site_averages',float(site_means.mean()),'micrograms/m^3','Unweighted mean of physical-site 2024 daily means','Descriptive monitored values only; not population-weighted or personal exposure.')
add('tract_centroid_nearest_monitor_distance_median',float(np.median(nearest)/1000),'km','Median straight-line distance from tract centroid to nearest monitor','Centroid distance is a geographic proxy, not resident location or pollution gradient.')
add('tract_centroid_nearest_monitor_distance_p90',float(np.percentile(nearest,90)/1000),'km','90th percentile of tract-centroid nearest-site distances','Straight-line distance.')
add('tract_centroid_nearest_monitor_distance_max',float(nearest.max()/1000),'km','Maximum tract-centroid nearest-site distance','Straight-line distance.')
for km in RADII_KM:
 covered=nearest<=km*1000; pc=float(pop[covered].sum())
 add(f'tracts_centroid_within_{km}km',int(covered.sum()),'tracts',f'Tract centroid within {km} km straight-line of any site')
 add(f'tracts_centroid_within_{km}km_share',100*covered.mean(),'percent of tracts',f'Count share with centroid within {km} km')
 add(f'population_in_tracts_centroid_within_{km}km',pc,'people (ACS estimate)',f'Sum populations for tracts with centroid within {km} km','Whole tract population assigned to centroid; not literal people within the radius.')
 add(f'population_share_tract_centroid_within_{km}km',100*pc/total_pop if total_pop else np.nan,'percent of ACS population',f'Population share in tracts with centroid within {km} km','Tracts may cross radius; not areal/population overlay.')
# Land-cover raster cell-center overlay with King tract polygons. Raster has no year metadata in tags.
with rasterio.open(DATA/'landcover_wa.tif') as src:
 county_raster=unary_union(tracts.to_crs(src.crs).geometry); win=from_bounds(*county_raster.bounds,transform=src.transform).round_offsets().round_lengths()
 arr=src.read(1,window=win,boundless=True,fill_value=src.nodata or 0); transform=src.window_transform(win)
 inc=geometry_mask([mapping(county_raster)],out_shape=arr.shape,transform=transform,invert=True,all_touched=False)
 valid=inc&(arr!=src.nodata)&(arr!=0); dev=np.isin(arr,list(DEVELOPED)); cell=abs(src.res[0]*src.res[1]); nvalid=int(valid.sum()); ndev=int((valid&dev).sum())
 add('county_landcover_valid_area',nvalid*cell/1e6,'km^2','Valid nonzero raster cell centers within King tract union','30 m cells; inclusion based on cell centers.')
 add('county_developed_land_area',ndev*cell/1e6,'km^2','Land-cover classes 21-24 within King tract union','Developed includes class 21; raster year not available in supplied tags.')
 add('county_developed_land_share',100*ndev/nvalid if nvalid else np.nan,'percent of valid raster area','Developed cells / valid raster cells')
 for km in RADII_KM:
  buffer=unary_union([p.buffer(km*1000) for p in site_geo.geometry]); buf=gpd.GeoSeries([buffer],crs=PROJECTED).to_crs(src.crs).iloc[0]
  inbuf=geometry_mask([mapping(buf)],out_shape=arr.shape,transform=transform,invert=True,all_touched=False)
  sel=inc&inbuf&(arr!=src.nodata)&(arr!=0); db=sel&dev; nsel=int(sel.sum()); ndb=int(db.sum())
  add(f'developed_land_within_{km}km_site_buffers',ndb*cell/1e6,'km^2',f'Developed cells inside union of {km} km site buffers clipped to county','Geographic overlap only.')
  add(f'developed_land_share_within_{km}km_site_buffers',100*ndb/nsel if nsel else np.nan,'percent of valid raster area',f'Developed cells / valid cells inside union site buffers of {km} km')
  add(f'county_developed_land_within_{km}km_buffers_share',100*ndb/ndev if ndev else np.nan,'percent of county developed area',f'County developed area inside union buffers of {km} km')
res=pd.DataFrame(records); res.to_csv(OUT/'results.csv',index=False,float_format='%.6f')
def val(key): return float(res.loc[res.metric==key,'value'].iloc[0])
note=f'''# Decision note: do 2024 PM2.5 monitors describe King County residents?

**Verdict: not adequately demonstrated by these inputs.** There are {len(sites)} unique 2024 monitoring locations, concentrated in Seattle rather than distributed across King County. The median tract-centroid distance to the nearest monitor is {val('tract_centroid_nearest_monitor_distance_median'):.1f} km; the 90th percentile is {val('tract_centroid_nearest_monitor_distance_p90'):.1f} km and the maximum is {val('tract_centroid_nearest_monitor_distance_max'):.1f} km. Only {val('population_share_tract_centroid_within_5km'):.1f}% of the ACS-estimated population is in tracts whose centroid lies within 5 km of a site. This is a tract-level proximity proxy, not a literal count of residents within 5 km.

A separate land-cover overlay estimates that developed classes 21–24 comprise {val('county_developed_land_share'):.1f}% of valid raster area in King County; {val('county_developed_land_within_5km_buffers_share'):.1f}% of county developed area falls within the union of 5-km site buffers. Buffer overlap shows geographic co-location, not that monitors represent every developed neighborhood or its pollution gradients.

The supplied daily file contains 2024 site observations; its unweighted mean of site-level daily means is {val('mean_of_daily_pm25_by_site_averages'):.2f} µg/m³, a monitor-only descriptive statistic. The inputs do **not** establish personal or residential exposure, population-weighted concentrations, within-tract variability, indoor exposures, time-activity, or spatial/temporal representativeness. No exposure or spatial prediction model is provided. Thus, the broad claim that readings adequately describe conditions experienced by King County residents is unsupported; the evidence supports readings at a small number of instruments and geographic proximity summaries only.

**Methods/caveats.** A physical site is a unique site number/coordinate combination; POCs at a shared coordinate count once. Distances are straight-line from tract centroids using EPSG:5070. ACS population is assigned to whole tracts for centroid-distance summaries, even when a tract crosses a radius. Developed land means raster classes 21–24; supplied raster tags do not specify its year. Raster buffer overlays are cell-center based and are geographic summaries, not exposure estimates.
'''
(OUT/'decision_note.md').write_text(note)
print('wrote',len(res),'metrics; sites',len(sites),'population',total_pop)
print(res[res.metric.isin(['monitoring_sites_2024','tract_centroid_nearest_monitor_distance_median','tract_centroid_nearest_monitor_distance_p90','tract_centroid_nearest_monitor_distance_max','population_share_tract_centroid_within_5km','county_developed_land_share','county_developed_land_within_5km_buffers_share'])][['metric','value','unit']].to_string(index=False))
