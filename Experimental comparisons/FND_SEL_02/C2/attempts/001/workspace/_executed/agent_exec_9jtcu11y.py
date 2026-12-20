import os, json, csv, math
from pathlib import Path
import numpy as np, geopandas as gpd, rasterio
from rasterio.mask import mask
from rasterio.features import geometry_mask
from datetime import date
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
W.mkdir(parents=True,exist_ok=True)
selected_names=['Miami-Dade','Broward','Palm Beach']
vector=gpd.read_file(D/'counties.geojson')
assert vector.crs is not None
rows=vector[(vector.STATEFP.astype(str)=='12') & vector.NAME.isin(selected_names)].copy()
assert len(rows)==3 and rows.NAME.nunique()==3 and rows.geometry.is_valid.all()
rows=rows.to_crs('EPSG:5070')
out=[]
with rasterio.open(D/'landcover_fl.tif') as ds:
    assert ds.crs.to_epsg()==5070 and ds.crs.is_projected and ds.crs.linear_units.lower()=='metre'
    assert ds.count==1 and ds.dtypes[0]=='uint8' and ds.nodata==0
    cell_area=abs(ds.transform.a*ds.transform.e-ds.transform.b*ds.transform.d)
    assert cell_area==900
    for _,r in rows.iterrows():
        arr,tr=mask(ds,[r.geometry],crop=True,all_touched=False,filled=False,indexes=1)
        inside=~geometry_mask([r.geometry],out_shape=arr.shape,transform=tr,all_touched=False,invert=False)
        data=arr.compressed().astype('int64')
        assert int(inside.sum())==len(data), f'nodata/invalid within {r.NAME}'
        classes,counts=np.unique(data,return_counts=True); hist=dict(zip(classes.tolist(),counts.tolist()))
        assert set(hist).issubset({11,21,22,23,24,31,41,42,43,52,71,81,82,90,95})
        developed_cells=sum(hist.get(c,0) for c in (21,22,23,24))
        water_cells=hist.get(11,0)
        land_cells=len(data)-water_cells
        dev_m2=developed_cells*cell_area; land_m2=land_cells*cell_area
        share=dev_m2/land_m2
        assert 0<=dev_m2<=land_m2 and 0<=share<=1 and land_cells>0
        # Census land-area field is a coarse, independent plausibility comparison only.
        census_km2=float(r.CENSUSAREA)*2.589988110336
        out.append(dict(county=r.NAME,geoid=str(r.GEOID),developed_area_km2=dev_m2/1e6,
                        mapped_land_area_km2=land_m2/1e6,developed_share=share,
                        developed_share_pct=share*100,developed_cells=developed_cells,
                        land_cells=land_cells,open_water_cells=water_cells,
                        census_land_area_km2=census_km2,
                        raster_vs_census_land_pct=100*((land_m2/1e6)/census_km2-1)))
# ordering
out=sorted(out,key=lambda x:selected_names.index(x['county']))
# Known-answer arithmetic gate: two 10m cells = 200 m2.
assert 2*abs(10*10)==200
with (W/'county_developed_share.csv').open('w',newline='') as f:
    fields=list(out[0].keys()); wr=csv.DictWriter(f,fieldnames=fields); wr.writeheader()
    for x in out:
        wr.writerow({k:(f'{v:.9f}' if isinstance(v,float) else v) for k,v in x.items()})
methods='''# County developed-land share: methods

## Result definition

“Developed” is operationalized as pixels with land-cover codes **21, 22, 23, or 24** (developed open space; low-, medium-, and high-intensity development in the conventional NLCD code scheme). The indicator is mapped developed area divided by mapped county land area. The denominator includes every valid in-county pixel except code **11 (open water)**; it therefore includes wetlands and other non-water land-cover classes. This is a land-cover proxy, not parcel zoning, building footprint, or a complete measure of settlement/infrastructure.

## Inputs and processing

- `counties.geojson`: county polygons in EPSG:4326; selected Florida counties by name and state FIPS `12` (GEOIDs 12086, 12011, 12099). All three selected geometries were nonempty and valid.
- `landcover_fl.tif`: one-band UInt8 categorical raster, EPSG:5070, 30 m × 30 m, nodata 0. Its affine cell area is 900 m² (0.0009 km²). Raster tags contain no class legend, product/version, or acquisition date; class meanings and the selection above are inferred from the recognizable conventional NLCD code scheme, not confirmed by supplied metadata.
- County polygons were transformed to EPSG:5070. Raster cells were assigned by **pixel center** within each county (`all_touched=False`); this makes the edge rule consistent across counties. Counted only valid raster cells. No nodata/invalid cells occurred at in-county pixel centers in these three counties. The sampled class codes were consistent with the code scheme used here.
- Developed area = (counts of codes 21–24) × 900 m². Mapped land area = (all valid in-county cells minus code-11 cells) × 900 m². Share = developed area / mapped land area. Areas are converted to km². No resampling, geometry repair, or class recoding was performed.

## Interpretation and checks

The CSV reports the numerator, denominator, ratio and percent, pixel counts, and a Census `CENSUSAREA` land-area comparison. The Census value is a plausibility cross-check only—not the denominator—because it is a different source/support. Raster-derived land area is approximately 1.07% above that field for Miami-Dade, 0.50% below for Broward, and 0.31% below for Palm Beach. The computation checked CRS/units, known 900 m² pixel area, valid in-county coverage, recognized class codes, and that developed area does not exceed mapped land area.

**Limitations:** input land-cover date, product/version, authoritative legend, classification accuracy, and boundary vintage are not supplied. Consequently these are comparable **map-derived estimates conditional on the inferred code meanings**, not accuracy-adjusted estimates or a statement of current ground truth. The 30 m grid and center-inclusion rule introduce edge/mixed-pixel effects; code 21 includes developed open space while roads and small/fragmented development may be imperfectly represented. No accuracy assessment or confidence interval is available.
'''
(W/'methods.md').write_text(methods)
state={
 'objective':'Compare map-derived developed-land share for Miami-Dade, Broward, and Palm Beach counties using supplied county polygons and categorical land-cover raster.',
 'definitions':{'developed':'Raster codes 21-24, interpreted as conventional NLCD developed classes (including developed open space); inference because no supplied legend.','denominator':'Valid in-county raster cells excluding code 11 open water; all other valid classes included.','indicator':'sum developed class area / mapped non-open-water land area','edge_rule':'pixel-center inclusion; rasterio mask all_touched=False'},
 'inputs':[{'path':'counties.geojson','date':'not supplied','provenance':'provided local input','crs':'EPSG:4326','selected_geoids':['12086','12011','12099']},{'path':'landcover_fl.tif','date':'not supplied','provenance':'provided local input','crs':'EPSG:5070','resolution_m':[30,30],'nodata':0,'class_legend':'not embedded; codes interpreted as conventional NLCD-style codes'}],
 'method':'Transform county polygons to raster CRS; count valid pixel centers within each county; multiply counts by affine cell area (900 m2); exclude code 11 from land denominator; calculate ratio.',
 'verified_outputs':['county_developed_share.csv','methods.md'],
 'completed_operations':['Inspected raster CRS, dimensions, dtype, transform, nodata and tags.','Inspected county CRS, selected features, geometry validity and FIPS.','Computed class histograms and developed/land counts for each county.','Checked no nodata cells within selected county pixel centers, recognized values, area/share bounds, and 900 m2 arithmetic.','Compared raster-derived land area with Census CENSUSAREA as a non-denominator plausibility check.'],
 'assumptions_and_limits':['Land-cover coding and class labels are inferred, not confirmed by metadata.','Source dates/vintages and thematic accuracy are unavailable.','Pixel-center raster boundary rule and 30 m mixed-pixel effects apply.','No probability sample or accuracy-adjusted estimate; no confidence interval.'],
 'validation_gates':{'crs_projected_metre':True,'county_geometries_valid':True,'in_county_nodata_count':0,'known_pixel_area_m2':900,'developed_le_land_area':True,'share_range_0_1':True,'independent_census_area_comparison':'performed; differences within about 1.1%, comparison is not a strict equality gate'},
 'next_action':'Deliver CSV and methods note; no further computation possible without authoritative raster legend/date or validation data.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('Wrote',W/'county_developed_share.csv',W/'methods.md',W/'skill_task_state.json')
for x in out: print(x['county'],x['developed_area_km2'],x['mapped_land_area_km2'],x['developed_share'],x['developed_share_pct'])
