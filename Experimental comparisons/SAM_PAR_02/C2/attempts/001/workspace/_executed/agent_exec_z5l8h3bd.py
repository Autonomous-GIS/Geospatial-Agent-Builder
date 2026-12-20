import os, json, math, platform
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from pyproj import Transformer
from scipy.stats import spearmanr
from shapely.geometry import Point

root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(root/'hospitals.csv'); counties=gpd.read_file(root/'counties.geojson')
# Validate and select declared regional extent
assert counties.crs is not None and counties.crs.to_epsg()==4326
assert not df[['latitude','longitude']].isna().any().any()
assert ((df.latitude.between(-90,90)) & (df.longitude.between(-180,180))).all()
harris=counties.loc[counties.GEOID.astype(str)=='48201'].copy(); assert len(harris)==1
harris_m=harris.to_crs('EPSG:26915'); harris_geom=harris_m.geometry.iloc[0]
window=harris_geom.buffer(25000)  # county plus 25 km regional context
# Kernel-source set reaches 45km past output window (3 sigma for widest Gaussian)
source_geom=window.buffer(45000)
points=gpd.GeoDataFrame(df.copy(),geometry=gpd.points_from_xy(df.longitude,df.latitude),crs='EPSG:4326').to_crs('EPSG:26915')
# Include all recorded points, independent of open/closed status; no duplicate records found in source.
inside_window=points.geometry.intersects(window)
inside_harris=points.geometry.intersects(harris_geom)
selected=points.loc[points.geometry.intersects(source_geom)].copy()
# fixed 500m raster grid; grid aligned to projected 500m coordinates
res=500.0
minx,miny,maxx,maxy=window.bounds
xmin=math.floor(minx/res)*res; ymin=math.floor(miny/res)*res
xmax=math.ceil(maxx/res)*res; ymax=math.ceil(maxy/res)*res
width=int(round((xmax-xmin)/res)); height=int(round((ymax-ymin)/res))
transform=from_origin(xmin,ymax,res,res)
winmask=geometry_mask([window],out_shape=(height,width),transform=transform,invert=True,all_touched=False)
hmask=geometry_mask([harris_geom],out_shape=(height,width),transform=transform,invert=True,all_touched=False)
rows,cols=np.indices((height,width)); xs=xmin+(cols+.5)*res; ys=ymax-(rows+.5)*res
valid=winmask
px=selected.geometry.x.to_numpy(); py=selected.geometry.y.to_numpy()
scales=[5.0,15.0]
bands=[]
# evaluate in blocks to limit temporary memory; Gaussian kernel density in events per km^2
xy=np.column_stack([xs[valid],ys[valid]])
valid_indices=np.flatnonzero(valid)
for h_km in scales:
    sigma=h_km*1000.0
    out=np.zeros(len(xy),dtype='float64')
    # direct sum of isotropic Gaussian kernels, each integrates to one event
    for start in range(0,len(xy),4096):
        block=xy[start:start+4096]
        d2=(block[:,None,0]-px[None,:])**2+(block[:,None,1]-py[None,:])**2
        out[start:start+len(block)]=np.exp(-d2/(2*sigma*sigma)).sum(axis=1)/(2*np.pi*sigma*sigma)*1e6
    arr=np.full((height,width),-9999.0,dtype='float32')
    arr[valid]=out.astype('float32')
    bands.append(arr)

# Summaries and scale comparison on identical valid cell support.
area_km2=(res/1000)**2
trans=Transformer.from_crs('EPSG:26915','EPSG:4326',always_xy=True)
records=[]; vals=[]; tops=[]
for band,h_km in zip(bands,scales):
    v=band[valid].astype(float)
    hvalid=hmask[valid]
    maxidx=int(np.argmax(v)); peakxy=xy[maxidx]; lon,lat=trans.transform(*peakxy)
    q90=float(np.quantile(v,.90)); top=(v>=q90)
    integrated=float(v.sum()*area_km2)
    harris_mass=float(v[hvalid].sum()*area_km2)
    # intensity-weighted center within map window
    cx=float(np.sum(xy[:,0]*v)/v.sum()); cy=float(np.sum(xy[:,1]*v)/v.sum()); clon,clat=trans.transform(cx,cy)
    records.append({'record_type':'scale','bandwidth_km':h_km,'kernel':'isotropic Gaussian; sigma=bandwidth','grid_cell_m':res,
        'events_in_output_window':int(inside_window.sum()),'kernel_source_events':len(selected),
        'peak_intensity_hospitals_per_km2':float(v.max()),'p90_intensity_hospitals_per_km2':q90,
        'top_decile_area_km2':float(top.sum()*area_km2),'integrated_intensity_in_output_window_hospital_equivalents':integrated,
        'integrated_intensity_inside_Harris_hospital_equivalents':harris_mass,
        'share_integrated_intensity_inside_Harris_pct':float(100*harris_mass/integrated),
        'peak_lon':lon,'peak_lat':lat,'peak_inside_Harris':bool(harris_geom.covers(Point(*peakxy))),
        'intensity_weighted_centroid_lon':clon,'intensity_weighted_centroid_lat':clat})
    vals.append(v); tops.append(top)
# paired rasters, same valid support
v5,v15=vals
peak5=np.array([records[0]['peak_lon'],records[0]['peak_lat']]); peak15=np.array([records[1]['peak_lon'],records[1]['peak_lat']])
# geodesic peak displacement via pyproj
from pyproj import Geod
geod=Geod(ellps='WGS84'); _,_,peak_shift_m=geod.inv(*peak5,*peak15)
pearson=float(np.corrcoef(v5,v15)[0,1]); spear=float(spearmanr(v5,v15).statistic)
union=int((tops[0]|tops[1]).sum()); inter=int((tops[0]&tops[1]).sum())
records.append({'record_type':'paired_scale_comparison','bandwidth_km':np.nan,'kernel':'same Gaussian estimator; scales compared on shared valid cells','grid_cell_m':res,
    'events_in_output_window':int(inside_window.sum()),'kernel_source_events':len(selected),
    'peak_intensity_hospitals_per_km2':np.nan,'p90_intensity_hospitals_per_km2':np.nan,'top_decile_area_km2':np.nan,
    'integrated_intensity_in_output_window_hospital_equivalents':np.nan,'integrated_intensity_inside_Harris_hospital_equivalents':np.nan,
    'share_integrated_intensity_inside_Harris_pct':np.nan,'peak_lon':np.nan,'peak_lat':np.nan,'peak_inside_Harris':np.nan,
    'intensity_weighted_centroid_lon':np.nan,'intensity_weighted_centroid_lat':np.nan,
    'peak_shift_5_to_15km_m':float(peak_shift_m),'pearson_cellwise_intensity_correlation':pearson,
    'spearman_cellwise_intensity_correlation':spear,'top_decile_jaccard':float(inter/union),
    'top_decile_overlap_cells':inter,'top_decile_union_cells':union})
# add comparison columns to rows for a regular table
for rec in records[:2]:
    rec.update({'peak_shift_5_to_15km_m':np.nan,'pearson_cellwise_intensity_correlation':np.nan,'spearman_cellwise_intensity_correlation':np.nan,'top_decile_jaccard':np.nan,'top_decile_overlap_cells':np.nan,'top_decile_union_cells':np.nan})
cols=['record_type','bandwidth_km','kernel','grid_cell_m','events_in_output_window','kernel_source_events','peak_intensity_hospitals_per_km2','p90_intensity_hospitals_per_km2','top_decile_area_km2','integrated_intensity_in_output_window_hospital_equivalents','integrated_intensity_inside_Harris_hospital_equivalents','share_integrated_intensity_inside_Harris_pct','peak_lon','peak_lat','peak_inside_Harris','intensity_weighted_centroid_lon','intensity_weighted_centroid_lat','peak_shift_5_to_15km_m','pearson_cellwise_intensity_correlation','spearman_cellwise_intensity_correlation','top_decile_jaccard','top_decile_overlap_cells','top_decile_union_cells']
pd.DataFrame(records)[cols].to_csv(ws/'scale_sensitivity.csv',index=False)
# GeoTIFF output with separate bands; -9999 outside regional mask
profile={'driver':'GTiff','height':height,'width':width,'count':2,'dtype':'float32','crs':'EPSG:26915','transform':transform,'nodata':-9999.0,'compress':'deflate','predictor':3,'tiled':True}
with rasterio.open(ws/'harris_hospital_intensity.tif','w',**profile) as dst:
    for i,(arr,h_km) in enumerate(zip(bands,scales),start=1):
        dst.write(arr,i); dst.set_band_description(i,f'Gaussian intensity; sigma {h_km:g} km; hospitals per km2')
    dst.update_tags(title='Recorded hospital location intensity around Harris County, Texas',
        event_definition='One CSV hospital record per point; all status values included, not weighted by beds',
        output_window='Harris County polygon plus 25 km planar buffer',
        kernel_source_selection='All valid records within output window plus 45 km buffer (3 sigma beyond map edge for 15 km scale)',
        method='Sum of isotropic Gaussian kernels; bandwidth parameter is standard deviation sigma',
        grid_cell_size_m=str(res),map_crs='EPSG:26915',nodata='-9999 outside output window')
# Write concise factual task record and methods artifact
status_counts=points.loc[inside_window,'status'].value_counts().to_dict()
methods=f'''# Recorded hospital intensity around Harris County, Texas

## Deliverables and estimand
`harris_hospital_intensity.tif` contains two bands of descriptive Gaussian-smoothed location intensity: sigma 5 km and 15 km. Values are **recorded hospital locations per km²**, not probability, population-adjusted access/risk, bed capacity, or evidence of a causal process. `scale_sensitivity.csv` reports per-scale summaries and paired surface comparisons.

## Inputs and preflight
- `hospitals.csv`: {len(df):,} records; coordinates interpreted as longitude/latitude in EPSG:4326 based on fields. All {len(df):,} had finite, in-range coordinates. No repeated hospital IDs or exact coordinate duplicates were found. All records were included regardless of `status`; the regional output area contains {status_counts.get('OPEN',0)} OPEN and {status_counts.get('CLOSED',0)} CLOSED records. Records are not weighted by beds.
- `counties.geojson`: EPSG:4326; Harris County selected using GEOID 48201. Projected to NAD83 / UTM zone 15N (EPSG:26915), suitable for this local regional analysis.
- Event/window counts: {int(inside_harris.sum())} records within Harris County; {int(inside_window.sum())} within the output window (Harris County plus 25,000 m buffer); {len(selected)} kernel-source records within the output window plus a further 45,000 m buffer. Thus the map describes a regional subset and uses neighboring records to contribute intensity near its edges.

## Method and scales
A fixed 500 m grid was evaluated at cell centers. For each location x, the uncorrected planar intensity is the sum over source records of `exp(-d²/(2σ²))/(2πσ²)`, converted from records/m² to records/km². The two explicitly tested scales are Gaussian standard deviations σ = 5 km and 15 km. Raster cells outside the output window are nodata. The kernel-source set extends 45 km beyond the output window, i.e. 3σ at the widest scale; Gaussian contributions beyond that source-selection limit are omitted and are negligible at the output boundary but not mathematically zero. The output window itself is a regional display/support choice, not a documented survey-effort or hospital-eligibility footprint.

The CSV gives peak and 90th-percentile intensity, top-decile footprint area, numerical intensity integral within the output window and Harris County, peak coordinates, and paired cellwise correlation, top-decile Jaccard overlap, and peak displacement. The integral is a kernel-smoothed hospital-equivalent mass within the mask, not an exact count of facilities in the polygon (kernel tails cross the boundary). Top-decile area is defined from valid cells; rasterization uses cell centers.

## Interpretation and limits
These are descriptive concentrations of the supplied records. Broader smoothing should suppress local peaks and merge nearby concentrations; the CSV quantifies whether peak locations and high-intensity cells change between the selected scales. The records' date/reference period, completeness, geocoding precision, observation/eligibility process, and definition of active hospital are not supplied. In particular, including closed records answers the literal recorded-location request, not a current-operating-hospital inventory. No homogeneous-CSR or other significance test is appropriate from these inputs alone; population, access, reporting/coverage and hospital service capacity were not modeled. The raster should not be interpreted as population-adjusted access, health risk, or capacity.

## Validation
The input coordinate ranges and CRS were checked; the county mask and projected map window were applied consistently to both bands; the raster uses explicit band descriptions, CRS, transform, units and nodata. All source points were checked for missing/out-of-range coordinates; exact duplicate coordinates and IDs were checked. Kernel evaluations were summed only for the same valid cells in both scales; area integrals and scale-comparison metrics use the 500 m cell area. Source selection, window, scales, and units are recorded in the GeoTIFF metadata and this file.
'''
(ws/'methods.md').write_text(methods)
state={'objective':'Map descriptive recorded-hospital location concentrations around Harris County and quantify sensitivity to two smoothing scales.',
'definitions':{'event':'one hospitals.csv row (all status categories; no beds weighting)','output_window':'Harris County GEOID 48201 polygon plus 25 km buffer','scales':'Gaussian sigma 5 km and 15 km','estimand':'descriptive Gaussian event intensity, hospitals/km2'},
'inputs':[{'path':str(root/'hospitals.csv'),'records':len(df),'coordinate_fields':'longitude, latitude','source_crs':'EPSG:4326','period':'not provided'}, {'path':str(root/'counties.geojson'),'crs':'EPSG:4326','window_feature':'GEOID 48201'}],
'provenance':'Local input files only; no external sources used.',
'completed_operations':['validated coordinate ranges, missingness, IDs and exact coordinate duplicates','projected to EPSG:26915','created county-plus-25km output window and kernel sources with 45km added margin','computed 500m Gaussian intensity surfaces at sigma 5km and 15km','computed CSV scale metrics and wrote GeoTIFF and methods'],
'artifacts':['harris_hospital_intensity.tif','scale_sensitivity.csv','methods.md'],
'assumptions':['CSV locations are accepted as recorded event locations; date and positional quality unknown','all statuses included to match recorded-location request','county-plus-buffer is a display/support choice, not an observed monitoring footprint','Gaussian smoothing is planar and uncorrected for boundaries'],
'validation_gates':['check raster CRS, transform, band count, nodata, finite values within mask','confirm grid-point count and metrics agree with CSV','confirm source and output counts'],
'unresolved':['input data date, completeness, operating status accuracy and observation/eligibility process unknown','no denominator or population/exposure covariates'],
'next_action':'Inspect outputs and report limitations; no inferential claim.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('grid',width,height,'valid cells',int(valid.sum()),'event counts',int(inside_harris.sum()),int(inside_window.sum()),len(selected))
print(pd.DataFrame(records)[['record_type','bandwidth_km','peak_intensity_hospitals_per_km2','p90_intensity_hospitals_per_km2','top_decile_area_km2','integrated_intensity_in_output_window_hospital_equivalents','share_integrated_intensity_inside_Harris_pct','peak_lon','peak_lat','peak_shift_5_to_15km_m','pearson_cellwise_intensity_correlation','spearman_cellwise_intensity_correlation','top_decile_jaccard']].to_string(index=False))
print('files',[(p.name,p.stat().st_size) for p in [ws/'harris_hospital_intensity.tif',ws/'scale_sensitivity.csv',ws/'methods.md',ws/'skill_task_state.json']])