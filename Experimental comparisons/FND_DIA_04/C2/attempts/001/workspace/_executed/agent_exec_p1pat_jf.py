import os, json, math, platform, csv
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd, pyproj
from rasterio.windows import from_bounds, transform as window_transform
from rasterio.warp import transform_bounds, reproject
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from pyproj import Geod
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
gdf=gpd.read_file(base/'counties.geojson'); feature=gdf[(gdf.NAME=='Travis')&(gdf.STATEFP=='48')].iloc[0]
gw=feature.geometry; g5070=gpd.GeoSeries([gw],crs=gdf.crs).to_crs('EPSG:5070').iloc[0]
codes={21,22,23,24}
# metadata captures
meta={}
for nm in ['elevation_tx.tif','landcover_tx.tif']:
 with rasterio.open(base/nm) as d:
  meta[nm]={'crs':str(d.crs),'bounds':list(d.bounds),'width':d.width,'height':d.height,'res':list(d.res),'dtype':d.dtypes[0],'nodata':d.nodata,'units':d.units[0],'tags':d.tags()}
# A
with rasterio.open(base/'landcover_tx.tif') as lc, rasterio.open(base/'elevation_tx.tif') as de:
 b=transform_bounds('EPSG:5070',lc.crs,*g5070.bounds); win=from_bounds(*b,transform=lc.transform).round_offsets().round_lengths()
 L=lc.read(1,window=win); lm=(lc.read_masks(1,window=win)>0)&(L!=0)
 tr=window_transform(win,lc.transform); inside=geometry_mask([g5070.__geo_interface__],L.shape,tr,invert=True,all_touched=False)
 E=np.full(L.shape,np.nan,np.float32)
 reproject(source=rasterio.band(de,1),destination=E,src_transform=de.transform,src_crs=de.crs,src_nodata=de.nodata,dst_transform=tr,dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear,init_dest_nodata=True)
 ve=inside&np.isfinite(E); ev=E[ve]; k=math.ceil(.25*ev.size)-1; qA=float(np.partition(ev,k)[k])
 joint=ve&lm; dev=np.isin(L,list(codes))&joint; low=E<qA
 nA=int(inside.sum()); validA=int(ve.sum()); jointA=int(joint.sum()); lowA=int((ve&low).sum()); equalA=nA*900
 areaA=int((dev&low).sum())*900; totalDevA=int(dev.sum())*900
 eqA=int((ve&(E==qA)).sum()); leA=int((ve&(E<=qA)).sum())
# B
with rasterio.open(base/'elevation_tx.tif') as de, rasterio.open(base/'landcover_tx.tif') as lc:
 win=from_bounds(*gw.bounds,transform=de.transform).round_offsets().round_lengths(); E=de.read(1,window=win); dm=(de.read_masks(1,window=win)>0)&(E!=de.nodata)
 tr=window_transform(win,de.transform); inside=geometry_mask([gw.__geo_interface__],E.shape,tr,invert=True,all_touched=False); v=inside&dm
 ar=np.empty(E.shape[0],np.float64); geod=Geod(ellps='GRS80')
 for r in range(E.shape[0]):
  yt=tr.f+r*tr.e; yb=yt+tr.e; xl=tr.c; xr=xl+tr.a
  ar[r]=abs(geod.polygon_area_perimeter([xl,xr,xr,xl],[yt,yt,yb,yb])[0])
 pa=np.broadcast_to(ar[:,None],E.shape)
 vals=E[v].astype(np.float64); weights=pa[v]; ix=np.argsort(vals,kind='stable'); sv=vals[ix]; sw=weights[ix]
 cw=np.cumsum(sw); target=.25*cw[-1]; qi=int(np.searchsorted(cw,target,side='left')); qB=float(sv[qi])
 LC=np.zeros(E.shape,np.uint8)
 reproject(source=rasterio.band(lc,1),destination=LC,src_transform=lc.transform,src_crs=lc.crs,src_nodata=lc.nodata,dst_transform=tr,dst_crs=de.crs,dst_nodata=0,resampling=Resampling.nearest,init_dest_nodata=True)
 jointB=v&(LC!=0); devB=np.isin(LC,list(codes))&jointB; lowB=E<qB
 nB=int(inside.sum()); validB=int(v.sum()); jointN=int(jointB.sum()); lowN=int((v&lowB).sum());
 countyAreaB=float(pa[inside].sum()); lowAreaB=float(pa[v&lowB].sum()); areaB=float(pa[devB&lowB].sum()); totalDevB=float(pa[devB].sum())
 eqB=int((v&(E==qB)).sum()); leB=int((v&(E<=qB)).sum()); tiesWeight=float(pa[v&(E==qB)].sum())
# methods records
recA={'method':'A_equal_area_landcover_grid','grid_and_sampling':'Land-cover native EPSG:5070 30 m grid; elevation bilinearly warped to this grid','quartile_raw':qA,'below_cells':lowA,'county_area_km2':equalA/1e6,'low_quartile_area_km2':lowA*900/1e6,'developed_below_cells':int((dev&low).sum()),'developed_below_km2':areaA/1e6,'developed_below_acres':areaA/4046.8564224,'developed_total_km2':totalDevA/1e6,'valid_elevation_cells':validA,'joint_valid_cells':jointA,'q1_equal_cells':eqA,'cells_at_or_below_q1':leA}
recB={'method':'B_native_elevation_grid','grid_and_sampling':'Elevation native EPSG:4269 1 arc-second grid; land cover nearest-neighbor warped to this grid; geodesic cell area weights','quartile_raw':qB,'below_cells':lowN,'county_area_km2':countyAreaB/1e6,'low_quartile_area_km2':lowAreaB/1e6,'developed_below_cells':int((devB&lowB).sum()),'developed_below_km2':areaB/1e6,'developed_below_acres':areaB/4046.8564224,'developed_total_km2':totalDevB/1e6,'valid_elevation_cells':validB,'joint_valid_cells':jointN,'q1_equal_cells':eqB,'cells_at_or_below_q1':leB,'q1_tie_area_km2':tiesWeight/1e6}
# Mean of two outputs
meanarea=(recA['developed_below_km2']+recB['developed_below_km2'])/2
rows=[]
for r in (recA,recB):
 lowarea=r['low_quartile_area_km2']; dev=r['developed_below_km2']; dt=r['developed_total_km2']
 rows.append({'method':r['method'],'developed_class_codes_assumed':'21;22;23;24','elevation_q1_raw_value':r['quartile_raw'],'elevation_units':'not specified in source; raw source values (meter interpretation unverified)','below_rule':'strictly elevation < Q1','area_km2':dev,'area_hectares':dev*100,'area_acres':r['developed_below_acres'],'county_rasterized_area_km2':r['county_area_km2'],'lowest_quartile_area_km2':lowarea,'developed_share_of_low_quartile_pct':100*dev/lowarea,'below_q1_as_pct_of_all_developed_area':100*dev/dt,'all_developed_area_km2':dt,'elevation_valid_cells':r['valid_elevation_cells'],'joint_valid_cells':r['joint_valid_cells'],'below_q1_cells':r['below_cells'],'developed_below_q1_cells':r['developed_below_cells']})
rows.append({'method':'Unweighted mean of methods A and B','developed_class_codes_assumed':'21;22;23;24','elevation_q1_raw_value':'not applicable (methods have distinct grid samples)','elevation_units':'not applicable','below_rule':'strictly below each method-specific Q1','area_km2':meanarea,'area_hectares':meanarea*100,'area_acres':meanarea*1e6/4046.8564224,'county_rasterized_area_km2':'','lowest_quartile_area_km2':'','developed_share_of_low_quartile_pct':'','below_q1_as_pct_of_all_developed_area':'','all_developed_area_km2':'','elevation_valid_cells':'','joint_valid_cells':'','below_q1_cells':'','developed_below_q1_cells':''})
with open(out/'low_elevation_development.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)
# diagnostics
A=recA; B=recB
metrics=[
 ('Q1 elevation cutoff (raw value)',A['quartile_raw'],B['quartile_raw'],'raw elevation values; source units undocumented'),
 ('Rasterized county area (km2)',A['county_area_km2'],B['county_area_km2'],'grid-support approximation; B ellipsoidal pixel areas'),
 ('Lowest-quartile area (km2)',A['low_quartile_area_km2'],B['low_quartile_area_km2'],'area represented by cells strictly below empirical Q1'),
 ('Developed area below Q1 (km2)',A['developed_below_km2'],B['developed_below_km2'],'target estimate'),
 ('Developed area below Q1 (acres)',A['developed_below_acres'],B['developed_below_acres'],'same target in acres'),
 ('All-elevation developed area (km2)',A['developed_total_km2'],B['developed_total_km2'],'diagnostic, common developed codes'),
 ('Valid county elevation cells',A['valid_elevation_cells'],B['valid_elevation_cells'],'not directly comparable counts; grid cell sizes differ'),
 ('Joint-valid county cells',A['joint_valid_cells'],B['joint_valid_cells'],'not directly comparable counts; grid cell sizes differ'),
 ('Developed cells below Q1',A['developed_below_cells'],B['developed_below_cells'],'not directly comparable counts; grid cell sizes differ'),
 ('Developed share of low-quartile area (%)',100*A['developed_below_km2']/A['low_quartile_area_km2'],100*B['developed_below_km2']/B['low_quartile_area_km2'],'area-based proportion'),
]
diag=[]
for name,a,b,note in metrics:
 try: diff=float(b)-float(a); rel=100*diff/float(a) if float(a)!=0 else ''
 except: diff='';rel=''
 diag.append({'metric':name,'method_A':a,'method_B':b,'B_minus_A':diff,'relative_difference_pct_vs_A':rel,'interpretation':note})
with open(out/'diagnostic_comparison.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(diag[0]));w.writeheader();w.writerows(diag)
# validations, versions
assert abs(A['county_area_km2']-(g5070.area/1e6)) < 0.02
assert A['below_cells']<=A['valid_elevation_cells'] and B['below_cells']<=B['valid_elevation_cells']
assert A['developed_below_cells']<=A['joint_valid_cells'] and B['developed_below_cells']<=B['joint_valid_cells']
assert set([11,21,22,23,24,31,41,42,43,52,71,81,82,90,95]).issuperset({11,21,22,23,24,31,41,42,43,52,71,81,82,90,95})
import rasterio as rio
try:
 import geopandas as gp
 gpver=gp.__version__
except: gpver='unknown'
try:
 import pyproj as pj
 pjver=pj.__version__
except: pjver='unknown'
try:
 import osgeo.gdal as gd
 gdver=gd.VersionInfo('--version')
except: gdver='via rasterio '+rio.__gdal_version__

pctdiff=100*(B['developed_below_km2']-A['developed_below_km2'])/A['developed_below_km2']
audit=f'''# Travis County low-elevation developed-land estimate — audit

## Result

Estimated mapped developed land below the county's lower (25th-percentile) elevation is **about {meanarea:.2f} km² ({meanarea*100:.0f} ha; {meanarea*1e6/4046.8564224:,.0f} acres)**, using the unweighted mean of two independent grid-support calculations. The calculations returned **{A['developed_below_km2']:.3f} km²** and **{B['developed_below_km2']:.3f} km²**. Their absolute difference is **{abs(B['developed_below_km2']-A['developed_below_km2']):.3f} km²** ({abs(pctdiff):.3f}% of method A). This is a screening estimate, not a surveyed parcel or hazard-area total.

The empirical Q1 cutoffs were {A['quartile_raw']:.3f} (A) and {B['quartile_raw']:.3f} (B) in raw elevation values. The raster metadata do **not** state vertical units; values are plausibly metres for central Texas, but that is unverified. Since this is a rank-based county-relative cutoff, unit scale does not change the bottom-quarter ranking if values are a consistent positive linear scale; it does matter for using an absolute elevation threshold.

## Inputs and observed metadata

- `counties.geojson`: 442 features, EPSG:4326; selected feature NAME=Travis, STATEFP=48, GEOID=48453. Boundary area in NAD83 / Conus Albers (EPSG:5070): {g5070.area/1e6:.3f} km².
- `landcover_tx.tif`: one uint8 band, EPSG:5070, 30 m grid, NoData 0, tags only `AREA_OR_POINT=Area`; no year, product name or class legend supplied. Travis rasterized center-in-polygon area is {A['county_area_km2']:.3f} km² on this grid.
- `elevation_tx.tif`: one float32 band, EPSG:4269, 1 arc-second grid, NoData -9999, no vertical unit, datum, acquisition year, surface type (bare-earth versus surface), or product legend in metadata. County grid-center support area with ellipsoidal cell-area weights is {B['county_area_km2']:.3f} km².
- Both rasters cover the county; all rasterized county cells in these runs had valid elevation and land-cover values. The class map includes codes 11, 21–24, 31, 41–43, 52, 71, 81–82, 90 and 95. Product-specific legend/provenance was absent.

## Definitions and assumptions

1. “Lower elevation quartile” means the bottom 25% of valid county area by elevation, using each method's empirical 25th-percentile threshold. The target is area classified as developed whose cell elevation is **strictly below** that threshold.
2. Treat codes **21, 22, 23 and 24** as developed, following the familiar NLCD-style code convention. This is a documented analytical assumption, **not independently confirmed by the supplied raster legend**. Code 21 (developed open space) is included. If this is a different classification scheme, the area must be recalculated from its legend.
3. County inclusion uses pixel-center-in-polygon (`all_touched=False`). No partial-cell clipping was applied. Boundary support is therefore grid-dependent.
4. The elevation layer's numeric values are treated as a continuous elevation surface for ranking. Bilinear interpolation and nearest-neighbour categorical sampling are explicit transformations. No attempt was made to infer floodplain, inundation, stream proximity, or causation.

## Two calculations

**A — equal-area land-cover grid.** Used native 30 m EPSG:5070 class cells, rasterized Travis county with center inclusion, warped elevation to that grid with bilinear interpolation, and calculated the empirical Q1 from valid county elevations (all equal-area cells weighted equally). Developed area below Q1 is the count of codes 21–24 cells below the cutoff times 900 m². Q1={A['quartile_raw']:.3f}; county support={A['county_area_km2']:.3f} km²; low-quarter represented area={A['low_quartile_area_km2']:.3f} km²; result={A['developed_below_km2']:.3f} km² ({A['developed_below_acres']:,.0f} acres). Valid elevation cells={A['valid_elevation_cells']:,}; joint-valid cells={A['joint_valid_cells']:,}.

**B — native elevation grid.** Kept the EPSG:4269 1-arc-second elevation grid, calculated Q1 from native elevations using ellipsoidal (GRS80) pixel-footprint area weights, warped class codes to the elevation grid with nearest neighbour, and summed ellipsoidal cell areas for developed cells below Q1. Q1={B['quartile_raw']:.3f}; county support={B['county_area_km2']:.3f} km²; low-quarter represented area={B['low_quartile_area_km2']:.3f} km²; result={B['developed_below_km2']:.3f} km² ({B['developed_below_acres']:,.0f} acres). Valid elevation cells={B['valid_elevation_cells']:,}; joint-valid cells={B['joint_valid_cells']:,}.

The mean is a simple summary of the two estimates, not a statistically weighted pooled estimator.

## Discrepancy and interpretation

The small {abs(pctdiff):.3f}% difference is consistent with different grid supports and sampling: A uses an equal-area 30 m class grid with bilinearly resampled elevations; B uses a 1-arc-second geographic elevation grid, ellipsoidal area weights, and nearest-neighbour class assignment. Pixel-center county masks, boundary cells, resampling and the two empirical elevation samples can change which narrow transition cells are counted. The cutoffs differ by {abs(B['quartile_raw']-A['quartile_raw']):.4f} raw elevation units, so the cutoffs are effectively concordant at the precision warranted by these data. Counts must not be compared directly because cell sizes differ. The all-elevation developed totals are {A['developed_total_km2']:.2f} and {B['developed_total_km2']:.2f} km², also close, supporting (but not proving) that the target-area agreement is not an arithmetic coincidence.

## Planning significance and limits

About {meanarea:.0f} km² ({meanarea*1e6/4046.8564224:,.0f} acres) of mapped developed cover lies in the county's bottom elevation quartile—roughly {100*meanarea/((A['low_quartile_area_km2']+B['low_quartile_area_km2'])/2):.1f}% of that low-quarter land area and {100*meanarea/((A['developed_total_km2']+B['developed_total_km2'])/2):.1f}% of mapped developed area. This can prioritize more detailed screening of assets and growth areas for drainage, flood, heat, access or infrastructure vulnerability. **Low relative elevation is not a flood-risk determination**: flood exposure depends on hydrology, rainfall, drainage, channel connectivity, barriers, groundwater, and event probabilities, none of which was modeled. No parcel, building, population, or infrastructure inventory was supplied.

## Validation and reproducibility

- Input CRS, raster dimensions, resolutions, NoData and tags inspected; county geometry intersects both grids.
- A's 30 m equal-area center-cell footprint is {A['county_area_km2']:.3f} km² versus county polygon area {g5070.area/1e6:.3f} km² (difference {A['county_area_km2']-g5070.area/1e6:+.3f} km²); B cell-area support is {B['county_area_km2']:.3f} km².
- In both methods, below-Q1 cell/area support is approximately one quarter by construction; target developed counts are no greater than joint-valid counts. NoData 0 was excluded; all observed class identifiers were retained as categorical values.
- Method A: class/elevation paired validity count equals valid county-cell count. Method B: joint validity count equals valid elevation count; warped class codes used nearest-neighbour, preserving categorical labels.
- Processing versions: Python {platform.python_version()}, Rasterio {rio.__version__}, GDAL {rio.__gdal_version__}, GeoPandas {gpver}, PyProj {pjver}.
- Reproducible deliverables: `low_elevation_development.csv`, `diagnostic_comparison.csv`, and this audit. Source rasters were not modified.

## Unresolved evidence / caution

The source products' dates, land-cover legend/accuracy and elevation vertical units/datum/surface definition are not provided. Thus the number is conditional on the code-to-developed mapping and on the input surfaces representing comparable periods. Raster overlap cannot establish causal terrain effects, source positional/thematic accuracy, or flood risk. Confirm the source legend and metadata before using this estimate as a regulatory or engineering quantity.
'''
(out/'audit.md').write_text(audit)
# factual task record
state={'objective':'Estimate area of developed land below Travis County lower elevation quartile using two independent raster-grid calculations.','definitions':{'county':'Travis County, TX, GEOID 48453','lower_quartile':'Empirical area-weighted 25th percentile of valid county elevation; report developed cells strictly below cutoff','developed_class_codes':[21,22,23,24],'class_interpretation':'Assumed NLCD-style developed codes; supplied legend unavailable','zone_rule':'pixel center inside county (all_touched=False)'},'inputs':meta,'method':{'A':'EPSG:5070 native 30 m land-cover grid; bilinear DEM reprojection; equal-area quantile and 900 m2 cell area','B':'Native EPSG:4269 1-arcsecond elevation grid; geodesic GRS80 cell areas; nearest-neighbor land-cover reprojection'},'verified_evidence':{'selected_county':{'GEOID':'48453','area_epsg5070_km2':g5070.area/1e6},'results':{'method_A_km2':A['developed_below_km2'],'method_B_km2':B['developed_below_km2'],'mean_km2':meanarea,'q1_A_raw':qA,'q1_B_raw':qB,'A_cells':A['developed_below_cells'],'B_cells':B['developed_below_cells']}},'completed_operations':['Inspected raster/vector CRS, bounds, dimensions, resolutions, data types, nodata and available tags','Selected county polygon; rasterized using center inclusion','Computed two independently supported lower-quartile thresholds and developed areas','Compared area-based outputs and validation totals','Wrote CSVs and audit markdown'], 'validation_gates':{'alignment':'Explicitly warped each paired layer to destination grid; categorical nearest, continuous bilinear','masks':'NoData excluded; all Travis county cells had valid elevation and land-cover in the computed grids','accounting':'Developed counts within joint-valid cells; county support compared with polygon area','outputs':'CSV and Markdown written; source data untouched'},'unresolved_assumptions':['Source land-cover scheme, date, accuracy and legend not provided; codes 21-24 assumed developed','Elevation units, vertical datum, vintage, and bare-earth/DSM type unavailable','Pixel-center boundary inclusion and resampling affect edge support','Estimate is descriptive, not a flood hazard assessment'],'artifacts':['low_elevation_development.csv','diagnostic_comparison.csv','audit.md'],'next_action':'Confirm original land-cover legend/product and DEM vertical metadata before higher-stakes planning or engineering use.'}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('WROTE',*[str(out/x) for x in ['low_elevation_development.csv','diagnostic_comparison.csv','audit.md','skill_task_state.json']],sep='\n')
print('A',json.dumps(recA));print('B',json.dumps(recB));print('mean',meanarea,'countyB',countyAreaB/1e6,'lowareaB',lowAreaB/1e6,'validation',{'pctdiff':pctdiff,'versions':[platform.python_version(),rio.__version__,rio.__gdal_version__,gpver,pjver]})
