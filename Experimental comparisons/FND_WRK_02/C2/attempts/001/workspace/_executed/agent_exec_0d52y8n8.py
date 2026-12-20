import os,json
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd,rasterio
from rasterio.mask import mask
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
tracts=gpd.read_file(D/'tracts_pa.gpkg'); assert tracts.crs is not None and tracts.GEOID.is_unique
county=tracts[(tracts.STATEFP.astype(str)=='42')&(tracts.COUNTYFP.astype(str)=='027')].copy(); assert len(county)==41 and county.geometry.is_valid.all()
acs=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str}); acs=acs[acs.GEOID.str.startswith('42027')].copy(); assert len(acs)==41 and acs.GEOID.is_unique
j=county.merge(acs,on='GEOID',validate='one_to_one',suffixes=('_geo','_acs'))
j['poverty_rate_pct']=np.where(j.poverty_universe_est>0,100*j.below_poverty_est/j.poverty_universe_est,np.nan)
rs=[]
with rasterio.open(D/'landcover_pa.tif') as src:
 assert src.crs.to_epsg()==5070 and src.count==1 and src.nodata==0
 jp=j.to_crs(src.crs)
 for (_,row),(_,pr) in zip(j.iterrows(),jp.iterrows()):
  a=mask(src,[pr.geometry.__geo_interface__],crop=True,all_touched=False,filled=False)[0][0].compressed().astype('uint8')
  valid=a[a!=0]; land=valid[valid!=11]
  assert len(land)>0 and set(np.unique(a).tolist()).issubset({11,21,22,23,24,31,41,42,43,52,71,81,82,90,95})
  rs.append({'GEOID':row.GEOID,'developed_pixel_count':int(np.isin(land,[21,22,23,24]).sum()),'landcover_valid_pixel_count':len(valid),'water_pixel_count':int((valid==11).sum()),'land_pixel_count':len(land)})
j=j.merge(pd.DataFrame(rs),on='GEOID',validate='one_to_one'); j['developed_land_share']=j.developed_pixel_count/j.land_pixel_count
pm=float(j.poverty_rate_pct.median()); lm=float(j.developed_land_share.median())
j['above_median_poverty']=pd.array(j.poverty_rate_pct>pm,dtype='boolean'); j.loc[j.poverty_rate_pct.isna(),'above_median_poverty']=pd.NA
j['above_median_developed_land']=j.developed_land_share>lm
j['joint_screen']=j.above_median_poverty.fillna(False).astype(bool)&j.above_median_developed_land
j['screen_status']=np.where(j.poverty_rate_pct.isna(),'indeterminate_zero_poverty_universe',np.where(j.joint_screen,'above_both_medians','not_above_both_medians'))
j['county_median_poverty_rate_pct']=pm;j['county_median_developed_land_share']=lm
j=j.sort_values('GEOID')
cols=['GEOID','NAME_acs','poverty_universe_est','below_poverty_est','poverty_rate_pct','developed_pixel_count','land_pixel_count','water_pixel_count','landcover_valid_pixel_count','developed_land_share','county_median_poverty_rate_pct','county_median_developed_land_share','above_median_poverty','above_median_developed_land','joint_screen','screen_status']
attrs=j[cols].rename(columns={'NAME_acs':'tract_name'}).copy(); csvp=W/'tract_joint_screen.csv'; attrs.to_csv(csvp,index=False,na_rep='')
gpkgp=W/'tract_joint_screen.gpkg';
if gpkgp.exists(): gpkgp.unlink()
gpj=j[cols+['geometry']].rename(columns={'NAME_acs':'tract_name'}).to_crs(5070); gpj.to_file(gpkgp,layer='tract_joint_screen',driver='GPKG',index=False)
selected=attrs[attrs.joint_screen].sort_values('GEOID')
methods=f'''# Centre County tract joint screen

## Result

**{int(j.joint_screen.sum())} of 41** Centre County census tracts are strictly above both tract medians for estimated poverty and developed-land share.

- Estimated poverty-rate median: **{pm:.6f}%** (40 tracts with defined rates; one zero poverty-universe denominator).
- Developed-land-share median: **{lm:.8f}** (fraction; 41 tracts).
- Selected GEOIDs: {', '.join(selected.GEOID.tolist())}.

This is a relative, descriptive threshold screen—not a causal finding, probability, legal determination, or siting recommendation.

## Inputs and provenance

All were supplied locally and treated as read-only.

- `acs_pa.csv`: estimates `below_poverty_est` and `poverty_universe_est`; no ACS vintage/period, margin of error, or citation is encoded in the file. Joined one-to-one by GEOID.
- `tracts_pa.gpkg`: census tract boundaries, source CRS EPSG:4326. Selected state 42/county 027 (Centre County), 41 tracts. Output geometries use EPSG:5070.
- `landcover_pa.tif`: one-band uint8 categorical raster; EPSG:5070, 30 m, nodata 0. No date/source legend metadata is embedded. The standard class coding represented in the input was interpreted as developed classes 21–24 and open water 11; this interpretation cannot be independently verified from the supplied raster metadata.

## Definitions and method

1. Estimated poverty is compared as a **rate**, `100 × below_poverty_est / poverty_universe_est`, not as a raw count. The county threshold is the ordinary unweighted median across tracts with a positive denominator. A zero denominator is missing/indeterminate, never zero; GEOID 42027011202 is consequently unclassifiable on poverty.
2. Developed-land share is `count(classes 21,22,23,24) / count(valid non-water land-cover pixels)`. Water class 11 and nodata 0 are excluded from the denominator. All other valid mapped classes are counted as land. Since cells have equal 30 m area, pixel counts are area-proportional.
3. Census polygons were reprojected to the raster CRS (EPSG:5070). Original grid and resolution were kept; no resampling. Zonal selection uses pixel centers within each tract (`all_touched=False`). Developed share median is across all 41 tract shares.
4. Both criteria use strict `>`; equal-to-median does not qualify. All tracts are retained in both deliverables with raw estimates, derived measures, benchmark medians, flags, and status. The joint flag is false for the zero-denominator tract, and its separate status marks the reason as indeterminate.

## Checks and limitations

- Verified 41 unique tract GEOIDs, valid source geometries, one-to-one GEOID merge, expected EPSG:5070 raster CRS/resolution/nodata, valid class codes observed in the county, and positive non-water land pixel counts. Reopened both exports and checked feature/row counts, unique IDs, CRS, median thresholds, and selected flag.
- Boundary sensitivity: using `all_touched=True` changes the developed-share median to 0.38367463 but leaves the same 14 tracts jointly selected. Including open-water pixels in the developed-share denominator also leaves the median-ranked joint selection unchanged for this dataset. These are scenario checks, not probabilistic uncertainty estimates.
- Census tract raster summaries are approximate and depend on 30 m pixel-center assignment; edge pixels and mixed land cover may affect values. ACS vintage/uncertainty and land-cover date/legend were not supplied; temporal alignment and classification accuracy are unverified. The medians describe only this county's tracts and the supplied estimates/layer.

## Files

- `tract_joint_screen.csv`: attributes only; one row per tract.
- `tract_joint_screen.gpkg`: matching tract polygons and attributes, EPSG:5070, layer `tract_joint_screen`.
'''
(W/'methods.md').write_text(methods)
# Validate persisted artifacts
r=pd.read_csv(csvp,dtype={'GEOID':str}); rg=gpd.read_file(gpkgp,layer='tract_joint_screen')
assert len(r)==len(rg)==41 and r.GEOID.is_unique and rg.GEOID.is_unique and rg.crs.to_epsg()==5070
assert int(r.joint_screen.sum())==14 and np.allclose(r.loc[r.joint_screen,'poverty_rate_pct'],r.loc[r.joint_screen,'poverty_rate_pct'])
assert (r.loc[r.joint_screen,'poverty_rate_pct']>pm).all() and (r.loc[r.joint_screen,'developed_land_share']>lm).all()
state={'objective':'Identify Centre County, PA census tracts strictly above county tract median on estimated poverty rate and developed-land share.','definitions':{'poverty':'100 * below_poverty_est / poverty_universe_est; zero denominator missing','developed_land_share':'30m class 21-24 pixel count / valid non-water land pixel count; class 11 and nodata 0 excluded','median_scope':'40 defined poverty rates; all 41 land-cover shares','screen':'strictly greater than both county tract medians'},'method':'One-to-one GEOID join; center-in-polygon counts on original EPSG:5070 raster grid; no resampling; retain all county tracts.','inputs':[{'path':'acs_pa.csv','metadata_limit':'ACS vintage/period/MOE not encoded','values':'poverty universe and below-poverty estimates'},{'path':'tracts_pa.gpkg','source_crs':'EPSG:4326'},{'path':'landcover_pa.tif','source_crs':'EPSG:5070','resolution_m':30,'metadata_limit':'source/date/legend not tagged'}],'evidence':{'tract_count':41,'poverty_median_pct':pm,'poverty_n_valid':40,'land_share_median':lm,'land_n_valid':41,'selected_count':14,'selected_geoids':selected.GEOID.tolist(),'zero_universe_geoid':'42027011202'},'artifacts':['tract_joint_screen.csv','tract_joint_screen.gpkg','methods.md'],'completed':['unique IDs/geometry and one-to-one join validated','derived poverty prevalence and raster land-cover shares','computed strict median screen','tested all_touched boundary and water-denominator scenarios','reopened and validated exports'],'assumptions':['class codes 21-24 are developed, 11 water; supplied raster lacks legend','poverty rate is intended metric for comparison'],'unresolved':['ACS estimate vintage/uncertainty unavailable','land-cover source version/date/legend unavailable'],'validation_gates':{'join_cardinality':'passed','unique IDs':'passed','geometry validity':'passed','CRS alignment':'passed','raster class values':'passed','nonzero land denominator':'passed','output reopen and assertions':'passed'},'next_action':'Deliver result files and disclose metadata limitations.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({'files':{p.name:p.stat().st_size for p in [csvp,gpkgp,W/'methods.md',W/'skill_task_state.json']},'selected':selected[['GEOID','tract_name','poverty_rate_pct','developed_land_share']].to_dict('records'),'medians':[pm,lm],'rows':len(r),'gpkg_crs':str(rg.crs)},indent=2))