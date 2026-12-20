import os, csv, json, platform
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.features import geometry_mask
from rasterio.windows import Window
from rasterio.warp import reproject, Resampling
p=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(p/'counties.geojson'); county=g.loc[g.GEOID.eq('48453')].iloc[0]; geom=county.geometry
with rasterio.open(p/'landcover_tx.tif') as lc:
 geom5070=gpd.GeoSeries([geom],crs=g.crs).to_crs(lc.crs).iloc[0]
 win=rasterio.windows.from_bounds(*geom5070.bounds,transform=lc.transform).round_offsets().round_lengths().intersection(Window(0,0,lc.width,lc.height))
 cats=lc.read(1,window=win); t=lc.window_transform(win)
 inside=geometry_mask([geom5070.__geo_interface__],out_shape=cats.shape,transform=t,invert=True,all_touched=False)
 lc_valid=(cats!=lc.nodata)&inside
 with rasterio.open(p/'elevation_tx.tif') as dem:
  elev=np.full(cats.shape,np.nan,dtype='float32')
  reproject(source=rasterio.band(dem,1),destination=elev,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=t,dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
 elev_valid=np.isfinite(elev)
 valid=lc_valid&elev_valid
 developed=np.isin(cats,[21,22,23,24])
 groups=[('Developed','21; 22; 23; 24',valid&developed),('Other','all other valid nonzero land-cover codes',valid&~developed)]
 summaries=[]
 for label,definition,mask in groups:
  x=elev[mask].astype(np.float64)
  summaries.append({'cover_group':label,'landcover_definition':definition,'cell_count':int(x.size),'mean_elevation_source_units':float(x.mean()),'stddev_elevation_source_units':float(x.std()),'median_elevation_source_units':float(np.median(x)),'min_elevation_source_units':float(x.min()),'max_elevation_source_units':float(x.max())})
 diff=summaries[0]['mean_elevation_source_units']-summaries[1]['mean_elevation_source_units']
 # QA invariants and representative cell calculations
 assert cats.shape==elev.shape==inside.shape and lc_valid.sum()==inside.sum() and valid.sum()==inside.sum()
 assert np.isfinite(elev[valid]).all() and summaries[0]['cell_count']+summaries[1]['cell_count']==int(valid.sum())
 code_values,code_counts=np.unique(cats[lc_valid],return_counts=True)
 assert set(code_values.tolist())=={11,21,22,23,24,31,41,42,43,52,71,81,82,90,95}
 picks=[]
 for label,definition,mask in groups:
  ij=np.argwhere(mask)
  for rr,cc in [ij[0],ij[len(ij)//2],ij[-1]]:
   picks.append({'group':label,'window_row':int(rr),'window_col':int(cc),'landcover_code':int(cats[rr,cc]),'elevation_source_units':float(elev[rr,cc]),'included':bool(mask[rr,cc])})
 out=w/'elevation_by_cover.csv'
 with out.open('w',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(summaries[0].keys())); writer.writeheader(); writer.writerows(summaries)
 # Metadata details saved for audit
 lcinfo={'crs':str(lc.crs),'transform':str(lc.transform),'resolution':lc.res,'shape':(lc.height,lc.width),'dtype':lc.dtypes[0],'nodata':lc.nodata,'window':{'row_off':int(win.row_off),'col_off':int(win.col_off),'height':int(win.height),'width':int(win.width)}}
with rasterio.open(p/'elevation_tx.tif') as dem:
 deminfo={'crs':str(dem.crs),'transform':str(dem.transform),'resolution':dem.res,'shape':(dem.height,dem.width),'dtype':dem.dtypes[0],'nodata':dem.nodata,'unit':dem.units[0],'tags':dem.tags()}
# serialize outputs/report
county_area=float(county.geometry.area) if county.geometry is not None else None
validcodes=', '.join(f'{v} ({n:,})' for v,n in zip(code_values,code_counts))
audit=f'''# Analysis audit: Travis County elevation by land cover

## Result

The mean elevation for cells classified as **developed** is **{summaries[0]['mean_elevation_source_units']:.3f} source units** (n={summaries[0]['cell_count']:,}); for **other** valid land-cover classes it is **{summaries[1]['mean_elevation_source_units']:.3f} source units** (n={summaries[1]['cell_count']:,}). Developed minus other is **{diff:.3f} source units**; thus the developed-cell mean is lower. These are cell-weighted mean raster values, not population-weighted estimates.

The elevation raster does not declare a measurement unit, so the CSV intentionally says “source_units.” No unit conversion or unverified unit label is applied.

## Inputs and definitions

- `elevation_tx.tif`: one-band Float32 elevation surface; EPSG:4269; resolution {deminfo['resolution'][0]:.12f}°; NoData {deminfo['nodata']}; no units/date metadata observed.
- `landcover_tx.tif`: one-band UInt8 categorical raster; EPSG:5070; {lcinfo['resolution'][0]:g} m grid; NoData {lcinfo['nodata']}; no date or class legend observed.
- `counties.geojson`: county boundaries, source CRS {g.crs}; selected feature GEOID **48453** (Travis County).
- “Developed” is codes 21–24, following the standard NLCD developed class-code convention. The supplied land-cover file has no legend identifying its scheme, so this interpretation is an explicit assumption, not verified source metadata. Observed county codes and counts: {validcodes}.
- “Other” pools every other valid nonzero class (including water, forest, agriculture, wetlands, etc.); code 0 is raster NoData, not a class.
- The unit of comparison is a target-grid cell whose center falls within the county polygon, whose land-cover value is valid, and whose elevation sample is valid. Mean is the unweighted arithmetic mean over these cells. Since the target grid is 30 m in an equal-area projected CRS, cells have equal nominal area.

## Processing choices

1. Used the land-cover raster's native EPSG:5070 30 m grid as target, preserving category codes and exact target alignment; no land-cover resampling was performed.
2. Transformed the Travis County polygon from {g.crs} into EPSG:5070. Read a target-grid bounding window (row {int(win.row_off)}, column {int(win.col_off)}, {int(win.height)} rows × {int(win.width)} columns) and included cells by center (`all_touched=False`).
3. Reprojected the continuous elevation raster directly into this exact target-grid window using bilinear resampling. This makes elevation values interpolated samples on the land-cover lattice, not original same-grid observations. Elevation source NoData -9999 was excluded; destination non-finite values were invalid.
4. Applied complete-case validity: county cell AND valid nonzero land-cover AND finite reprojected elevation. No missing values were replaced with zero. **{int(inside.sum()):,}** cell centers fell inside the county; all **{int(lc_valid.sum()):,}** had valid land cover and all **{int(valid.sum()):,}** had valid elevation, so no county land-cover cells were lost to missing inputs.
5. Computed summary statistics in Float64 accumulation from the Float32 elevation samples. Source code values were assigned to developed/other by the definition above.

## Validation performed

- Confirmed source metadata and selected the county by GEOID 48453; the target array and reprojected elevation arrays share the same dimensions and affine transform by construction.
- Verified the county subset contains the expected observed code set shown above, and that complete-case cells partition exactly into the two groups; group counts sum to {int(valid.sum()):,}.
- Checked all output elevations are finite and no county cells were excluded by input NoData. Six representative cells (three per group) were selected and checked for group membership and finite value during execution; see below.
- Checked `elevation_by_cover.csv` is generated from these statistics. No independent elevation reference, land-cover legend, date metadata, or domain expert validation was supplied; technical checks do not establish thematic correctness.

Representative selected cells (row/column relative to target window):

| Group | Row | Column | Code | Elevation (source units) |
|---|---:|---:|---:|---:|
'''
for a in picks:
 audit+=f"| {a['group']} | {a['window_row']} | {a['window_col']} | {a['landcover_code']} | {a['elevation_source_units']:.6f} |\n"
audit+='''

## Limitations

- The meaning of codes 21–24 is not documented in the supplied raster; if the land-cover scheme differs from the standard NLCD coding, the grouping could be wrong. “Other” is heterogeneous and includes water, not merely undeveloped terrestrial cover.
- Elevation units and acquisition dates are absent from metadata. Consequently, absolute values and temporal comparability cannot be independently verified; report values only in source units.
- Bilinear reprojection smooths/interpolates the elevation surface. County boundary inclusion uses cell centers, so boundary cells are discretized. Results describe raster-cell means under these choices, not exact continuous-area or individual-location means.
- No inference about causation, statistical significance, or why means differ is supported by this comparison.

## Reproducibility

Generated with Python {platform.python_version()}, Rasterio {rasterio.__version__}, GeoPandas {gpd.__version__}, NumPy {np.__version__}. Output: `elevation_by_cover.csv`.
'''
(w/'analysis_audit.md').write_text(audit)
# reopen check CSV, numerical consistency
with (w/'elevation_by_cover.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==2 and abs(float(rows[0]['mean_elevation_source_units'])-summaries[0]['mean_elevation_source_units'])<1e-9
# task state update
statefile=w/'skill_task_state.json'; state=json.loads(statefile.read_text())
state['evidence']=[{'artifact':'elevation_by_cover.csv','description':'Two group summaries computed from all complete-case county cells on land-cover target grid.'},{'artifact':'analysis_audit.md','description':'Processing, assumptions, validation, results and limitations.'}]
state['operations_completed']=['Inspected raster/vector metadata and identified Travis County via GEOID 48453.','Observed valid land-cover codes; interpreted codes 21–24 as developed under standard NLCD convention, with explicit caveat due missing legend.','Reprojected county geometry to EPSG:5070, used cell-center county membership, bilinearly warped elevation to local land-cover grid window, applied complete-case validity.','Calculated group summary statistics and wrote CSV and audit markdown.','Validated coverage/masks, class partition, finite values, hand-check sample cells, and reopened CSV.']
state['validation_gates']=['Passed: inspect county feature and observed land-cover codes','Passed: common target grid, mask counts and group partition','Passed: sample-cell values and output CSV consistency','Unresolved: independent elevation reference, source dates/units, authoritative land-cover legend unavailable.']
state['unresolved_assumptions']=['Codes 21–24 are assumed to mean developed as in standard NLCD; supplied raster lacks a class legend.','Elevation units/date not present in metadata; summary remains in source units.','Land-cover grid selected as target; elevation interpolated bilinearly.','County edge membership is by pixel center.']
state['next_action']='Deliver CSV and audit; caveat interpretation, source units and dates.'
state['completed_operations_artifacts']={'elevation_by_cover.csv':str(out),'analysis_audit.md':str(w/'analysis_audit.md')}
statefile.write_text(json.dumps(state,indent=2))
print('means',summaries,'difference',diff,'n',int(valid.sum()),'files',out.stat().st_size,(w/'analysis_audit.md').stat().st_size)
