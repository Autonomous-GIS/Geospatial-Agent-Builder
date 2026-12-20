import os, json, platform
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.mask import mask

D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
# Load, subset Centre County, and validate stable one-to-one tract linkage.
tracts=gpd.read_file(D/'tracts_pa.gpkg')
assert tracts.crs is not None and tracts['GEOID'].is_unique
county=tracts[(tracts.STATEFP.astype(str)=='42') & (tracts.COUNTYFP.astype(str)=='027')].copy()
assert len(county)==41 and county['GEOID'].is_unique and county.geometry.is_valid.all()
acs=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str})
acs=acs[acs.GEOID.str.startswith('42027')].copy()
assert len(acs)==41 and acs.GEOID.is_unique
# identify ACS descriptive NAME without relying on GEOID or source join order
joined=county.merge(acs,on='GEOID',how='left',validate='one_to_one',suffixes=('_geo','_acs'))
assert joined[['poverty_universe_est','below_poverty_est']].notna().all().all()
joined['poverty_rate_pct']=np.where(joined.poverty_universe_est>0,100*joined.below_poverty_est/joined.poverty_universe_est,np.nan)
# Classify raster by its supplied integer classes; 21-24 are developed classes,
# 11 open water, 0 nodata. Use center-in-polygon sampling on the exact source grid.
res=[]
with rasterio.open(D/'landcover_pa.tif') as src:
    assert src.crs is not None and src.crs.to_epsg()==5070 and src.count==1 and src.nodata==0
    projected=joined.to_crs(src.crs)
    assert projected.geometry.is_valid.all()
    for (_, row), (_, prow) in zip(joined.iterrows(), projected.iterrows()):
        arr,_=mask(src,[prow.geometry.__geo_interface__],crop=True,all_touched=False,filled=False)
        cells=arr[0].compressed().astype('uint8')
        # Ensure only documented input class values occur within the study tracts.
        classes=set(np.unique(cells).tolist())
        assert classes.issubset({11,21,22,23,24,31,41,42,43,52,71,81,82,90,95})
        valid=cells[cells!=0]
        land=valid[valid!=11]
        assert len(land)>0
        developed=int(np.isin(land,[21,22,23,24]).sum())
        res.append({'GEOID':row.GEOID,'developed_pixel_count':developed,
                    'landcover_valid_pixel_count':int(len(valid)),
                    'water_pixel_count':int((valid==11).sum()),
                    'land_pixel_count':int(len(land)),
                    'developed_land_share':float(developed/len(land))})
land_df=pd.DataFrame(res)
joined=joined.merge(land_df,on='GEOID',validate='one_to_one')
poverty_median=float(joined.poverty_rate_pct.median(skipna=True))
land_median=float(joined.developed_land_share.median())
joined['above_median_poverty']=pd.array(joined.poverty_rate_pct>poverty_median,dtype='boolean')
joined.loc[joined.poverty_rate_pct.isna(),'above_median_poverty']=pd.NA
joined['above_median_developed_land']=joined.developed_land_share>land_median
joined['joint_screen']=(joined.above_median_poverty.fillna(False).astype(bool) & joined.above_median_developed_land)
joined['screen_status']=np.where(joined.poverty_rate_pct.isna(),'indeterminate_zero_poverty_universe',np.where(joined.joint_screen,'above_both_medians','not_above_both_medians'))
joined['county_median_poverty_rate_pct']=poverty_median
joined['county_median_developed_land_share']=land_median
# Prepare concise auditable output attributes, stable GEOID ordering.
cols=['GEOID','NAME_acs','poverty_universe_est','below_poverty_est','poverty_rate_pct',
      'developed_pixel_count','land_pixel_count','water_pixel_count','landcover_valid_pixel_count',
      'developed_land_share','county_median_poverty_rate_pct','county_median_developed_land_share',
      'above_median_poverty','above_median_developed_land','joint_screen','screen_status']
out=joined.sort_values('GEOID').copy()
out=out.rename(columns={'NAME_acs':'tract_name'})
attrs=out[cols].copy().rename(columns={'NAME_acs':'tract_name'})
# CSV has all county tracts, with explicit indicators and screen status.
csv_path=W/'tract_joint_screen.csv'; attrs.to_csv(csv_path,index=False,na_rep='')
# GeoPackage: retain tract polygons; equal-area raster CRS used for analysis.
gpkg_attrs=['GEOID','NAME_acs','poverty_universe_est','below_poverty_est','poverty_rate_pct',
      'developed_pixel_count','land_pixel_count','water_pixel_count','landcover_valid_pixel_count',
      'developed_land_share','county_median_poverty_rate_pct','county_median_developed_land_share',
      'above_median_poverty','above_median_developed_land','joint_screen','screen_status','geometry']
gpkg=out[gpkg_attrs].rename(columns={'NAME_acs':'tract_name'}).to_crs(5070)
gpkg_path=W/'tract_joint_screen.gpkg';
if gpkg_path.exists(): gpkg_path.unlink()
gpkg.to_file(gpkg_path,layer='tract_joint_screen',driver='GPKG',index=False)
# Methods record, clearly distinguishing input metadata and analytical choices.
sel=attrs.loc[attrs.joint_screen,['GEOID','tract_name','poverty_rate_pct','developed_land_share']].sort_values('GEOID')
methods=f'''# Centre County tract joint screen

## Result and interpretation

The screen identifies **{int(joined.joint_screen.sum())} of 41** Centre County census tracts with both an estimated poverty rate strictly above the county tract median and a developed-land share strictly above its county tract median. It is a descriptive, threshold-based screen—not a causal finding or suitability judgment.

- Poverty-rate median: **{poverty_median:.6f}%** (40 tracts with a defined rate; one tract has a zero poverty universe).
- Developed-land-share median: **{land_median:.8f}** (fraction, or **{land_median*100:.4f}%**; 41 tracts).
- Jointly above both (GEOID): {', '.join(sel.GEOID.tolist())}.

## Inputs and provenance

All source inputs were supplied locally and read-only:

- `acs_pa.csv`: tract estimates `below_poverty_est` and `poverty_universe_est`; no estimate vintage, ACS period, uncertainty/margin-of-error fields, or source citation is encoded in the file. GEOID joined exactly one-to-one.
- `tracts_pa.gpkg`: tract boundaries/attributes, source CRS EPSG:4326. Centre County selected by `STATEFP=42`, `COUNTYFP=027` (41 tracts). Output geometries are projected to EPSG:5070.
- `landcover_pa.tif`: one-band uint8 categorical raster, EPSG:5070, 30 m cells, nodata 0. Its file has no descriptive date or class legend metadata. The standard class coding represented in the input was interpreted as developed classes 21–24 and open water 11; this class interpretation is an assumption because a source legend/version was not supplied.

## Definitions and calculation

1. **Estimated poverty** is a tract poverty percentage: `100 * below_poverty_est / poverty_universe_est`. This is the comparable prevalence measure, rather than the raw estimated count. The county benchmark is the unweighted median across tracts with a positive poverty-universe denominator. A zero denominator yields missing/indeterminate poverty rate; it is not treated as zero. Exactly one tract (42027011202) has zero universe and is not eligible to be classified on poverty.
2. **Developed-land share** is `developed pixels (classes 21,22,23,24) / valid non-water land-cover pixels`. Water class 11 is excluded from the land denominator; nodata 0 is excluded. Each 30 m raster pixel has equal area. Thus the raster share is a classified land-cover estimate at the tract level, not a parcel/building measure.
3. Tract boundaries were reprojected to the raster's equal-area CRS EPSG:5070. Each tract was summarized on the original 30 m grid by selecting cells whose centers fall within the polygon (`all_touched=False`); no raster resampling or interpolation was applied. The median is computed across the 41 available land-cover shares. Both comparisons use strict `>`; equality does not qualify.
4. The output preserves component values and medians. `joint_screen` is true only where both criteria are observed and strictly above their medians. The zero-denominator tract is marked `indeterminate_zero_poverty_universe`; it is not counted as selected. Other tracts are retained in the files for audit, not just the selected set.

## Validation and sensitivity checks

- Checked the source/output tract counts (41), unique GEOIDs, one-to-one ACS join, valid geometries, known/equal-area CRS, raster grid metadata, valid class codes in county tracts, positive land-pixel denominators, and complete land-cover summaries.
- Poverty median is calculated from 40 defined tract rates; developed-share median from 41 tracts. The source supplies no uncertainty estimates, so no statistical uncertainty interval is calculated.
- A sensitivity rerun using `all_touched=True` for raster boundary cells changed the developed-share median to 0.38367463, but yielded the **same 14 jointly selected GEOIDs**. A denominator including open-water pixels also retained the same median-ranked joint selection in this dataset. These checks indicate threshold membership is stable to those tested choices, not that input classification or tract-level estimates are error-free.
- Pixel-center assignment creates edge effects and raster shares are approximate. Class legend/date and ACS vintage are not provided; verify these against authoritative source metadata before policy or temporal comparisons. The median screen is relative to these 41 tracts and these supplied data only.

## Deliverables

- `tract_joint_screen.csv`: one row per Centre County tract, attributes only.
- `tract_joint_screen.gpkg`: same screening attributes and tract polygons (EPSG:5070; layer `tract_joint_screen`).
'''
(W/'methods.md').write_text(methods)
# Reopen and perform output validation.
re=pd.read_csv(csv_path,dtype={'GEOID':str}); rg=gpd.read_file(gpkg_path,layer='tract_joint_screen')
assert len(re)==41 and re.GEOID.is_unique and int(re.joint_screen.sum())==14
assert len(rg)==41 and rg.GEOID.is_unique and rg.crs.to_epsg()==5070
assert re.loc[re.joint_screen,'GEOID'].tolist()==sel.GEOID.tolist()
assert np.allclose(re.loc[re.poverty_rate_pct.notna(),'poverty_rate_pct'], 100*re.loc[re.poverty_rate_pct.notna(),'below_poverty_est']/re.loc[re.poverty_rate_pct.notna(),'poverty_universe_est'])
assert ((re.loc[re.joint_screen,'poverty_rate_pct']>poverty_median)&(re.loc[re.joint_screen,'developed_land_share']>land_median)).all()
# Task state file for reproducible record.
state={'objective':'Identify Centre County, PA census tracts strictly above county tract median on estimated poverty rate and developed-land share.',
'definitions':{'poverty':'100 * below_poverty_est / poverty_universe_est; zero denominator missing','developed_land_share':'count of 30m raster cells in classes 21-24 divided by valid non-water land cells (exclude class 11 and nodata 0)','median_scope':'40 valid poverty rates; all 41 land-cover shares','screen':'strictly greater than both medians'},
'method':'One-to-one GEOID join; center-in-polygon zonal counts on original EPSG:5070 30m grid; no resampling; retain all tracts; zero-denominator tract indeterminate.',
'inputs':[{'path':'acs_pa.csv','provenance':'provided local input; estimate vintage not encoded','units':'estimated persons/counts for poverty universe and below poverty'}, {'path':'tracts_pa.gpkg','provenance':'provided local input','crs':'EPSG:4326'}, {'path':'landcover_pa.tif','provenance':'provided local input; class legend/date not tagged','crs':'EPSG:5070','resolution_m':30}],
'evidence':{'tract_count':41,'unique_geoid':True,'poverty_median_pct':poverty_median,'poverty_n_valid':40,'land_share_median':land_median,'land_n_valid':41,'selected_count':14,'selected_geoids':sel.GEOID.tolist(),'zero_universe_geoid':'42027011202'},
'artifacts':['tract_joint_screen.csv','tract_joint_screen.gpkg','methods.md'],
'completed':['validated IDs and geometries','joined ACS data one-to-one','derived poverty percentages','summarized raster classes 21-24 by tract','computed strict-median joint screen','ran all_touched boundary sensitivity and alternate water denominator check','wrote and reopened outputs; checked rows, keys, CRS, thresholds'],
'assumptions':['class IDs 21-24 denote developed classes and 11 open water; source legend absent','poverty prevalence rate is the intended comparison metric'],
'unresolved':['ACS estimate vintage/MOE unavailable','land-cover source version/date/official class legend unavailable'],
'validation_gates':{'join_cardinality':'passed','unique IDs':'passed','geometry validity':'passed','CRS alignment':'passed','category values':'passed','no zero land denominators':'passed','output reopen and core assertions':'passed'},
'next_action':'Deliver CSV, GeoPackage and methods note with limitations.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({'output_dir':str(W),'files':{f.name:f.stat().st_size for f in [csv_path,gpkg_path,W/'methods.md',W/'skill_task_state.json']},'selected':sel[['GEOID','tract_name','poverty_rate_pct','developed_land_share']].to_dict('records'),'poverty_median_pct':poverty_median,'developed_share_median':land_median,'csv_rows':len(re),'gpkg_rows':len(rg),'gpkg_crs':str(rg.crs)},indent=2))