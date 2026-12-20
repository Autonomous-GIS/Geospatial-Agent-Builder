#!/usr/bin/env python3
"""Build a traceable analysis package from the two supplied Brooklyn source files.

No source files are modified. Run in the supplied GIS Python environment with
AGENT_DATA_DIR and AGENT_WORKSPACE set.
"""
from __future__ import annotations
import os, json, hashlib, datetime, platform, importlib.metadata
from pathlib import Path
import numpy as np
import pandas as pd
from pyproj.datadir import get_data_dir
# Keep GDAL/OGR's PROJ data path aligned with pyproj when the environment does
# not provide a usable PROJ_LIB; avoids implicit/broken CRS database lookup.
proj_lib=os.environ.get('PROJ_LIB')
if not proj_lib or not (Path(proj_lib)/'proj.db').is_file():
    os.environ['PROJ_LIB']=get_data_dir()
import geopandas as gpd
from shapely import wkt, to_wkt
from pyproj import Transformer

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
FAC_SRC = DATA / 'facilities_brooklyn.csv'
NTA_SRC = DATA / 'nta_brooklyn.gpkg'
GPKG = OUT / 'brooklyn_facilities.gpkg'
CSV = OUT / 'brooklyn_facilities_analysis.csv'
REVIEW = OUT / 'brooklyn_facilities_review.csv'

CODE_FIELDS = ['zipcode','borocode','bin','bbl','cd','council','ct2010','ct2020',
               'nta2010','nta2020','schooldist','policeprct']
TEXT_FIELDS = ['uid','facname','addressnum','streetname','address','city','boro','facgroup',
               'facsubgrp','factype','captype','optype','opname','opabbrev',
               'overlevel','overagency','overabbrev','datasource','facdomain','servarea']


def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def canonical_code(v):
    """Normalize numeric-looking source identifiers to text, without losing 0."""
    if pd.isna(v):
        return None
    s=str(v).strip().replace(',','')
    if not s:
        return None
    try:
        n=float(s)
        if np.isfinite(n) and n.is_integer():
            return str(int(n))
    except (ValueError, TypeError):
        pass
    return s


def value_counts(s):
    return {str(k):int(v) for k,v in s.value_counts(dropna=False).items()}

def series_exact(a,b):
    if pd.api.types.is_numeric_dtype(a.dtype) and pd.api.types.is_numeric_dtype(b.dtype):
        av=pd.to_numeric(a,errors='coerce').to_numpy(dtype='float64')
        bv=pd.to_numeric(b,errors='coerce').to_numpy(dtype='float64')
        return bool(np.array_equal(av,bv,equal_nan=True))
    av=a.astype('string').fillna('<NULL>').reset_index(drop=True)
    bv=b.astype('string').fillna('<NULL>').reset_index(drop=True)
    return bool(av.equals(bv))

# Read and inspect the complete source table (one row remains one source record).
raw=pd.read_csv(FAC_SRC,low_memory=False)
if len(raw) != 10030 or raw['uid'].isna().any() or raw['uid'].duplicated().any():
    raise ValueError('Unexpected facility row count or source uid integrity change.')
if not raw['boro'].eq('BROOKLYN').all() or not raw['borocode'].eq(3).all():
    raise ValueError('Supplied facilities file is not uniformly Brooklyn/borocode 3.')

# Explicit field typing. Numeric-looking identifiers become text keys. Source 0
# values are retained as 0; only absent source values become null.
df=raw.drop(columns=['geometry']).copy()
for c in TEXT_FIELDS:
    df[c]=raw[c].map(lambda x: None if pd.isna(x) else str(x))
for c in CODE_FIELDS:
    df[c]=raw[c].map(canonical_code)
for c in ['latitude','longitude','capacity']:
    df[c]=pd.to_numeric(raw[c],errors='coerce')
for c in ['xcoord','ycoord']:
    df[c]=pd.to_numeric(raw[c].astype('string').str.replace(',','',regex=False),errors='coerce').astype('float64')
# Fail if meaningful non-null numeric input was silently lost.
for c in ['latitude','longitude','capacity','xcoord','ycoord']:
    if raw[c].notna().sum() != df[c].notna().sum():
        raise ValueError(f'Numeric parse created nulls for {c}.')
df['capacity']=df['capacity'].astype('int64')

# Geometry comes from the source WKT, not from a geocoder or the zero-coordinate
# placeholder. CRS is assigned only after matching transformed WKT to source lon/lat.
source_geom=raw['geometry']
geoms=[]
for val in source_geom:
    if pd.isna(val):
        geoms.append(None)
    else:
        geom=wkt.loads(val)
        if geom.geom_type != 'Point' or geom.is_empty or not geom.is_valid:
            raise ValueError('Unexpected/invalid source geometry.')
        geoms.append(geom)
fac=gpd.GeoDataFrame(df,geometry=gpd.GeoSeries(geoms,index=df.index,crs='EPSG:2263'),crs='EPSG:2263')
if fac['uid'].duplicated().any() or fac.geometry.notna().sum()!=9882:
    raise ValueError('Unexpected UID/geometry count.')
# Independently verify the projected CRS against every supplied lon/lat pair.
valid_geom_idx=fac.index[fac.geometry.notna()]
xy=np.array([fac.geometry.loc[i].coords[0] for i in valid_geom_idx])
tx,ty=Transformer.from_crs('EPSG:2263','EPSG:4326',always_xy=True).transform(xy[:,0],xy[:,1])
ref_lon=fac.loc[valid_geom_idx,'longitude'].to_numpy()
ref_lat=fac.loc[valid_geom_idx,'latitude'].to_numpy()
max_lon_resid=float(np.max(np.abs(np.asarray(tx)-ref_lon)))
max_lat_resid=float(np.max(np.abs(np.asarray(ty)-ref_lat)))
xy_source=np.column_stack([fac.loc[valid_geom_idx,'xcoord'].to_numpy(),fac.loc[valid_geom_idx,'ycoord'].to_numpy()])
max_xy_resid=float(np.max(np.abs(xy-xy_source)))
if max(max_lon_resid,max_lat_resid)>2e-10 or max_xy_resid>3e-5:
    raise ValueError('Coordinate CRS/field consistency check exceeded tolerance.')

# Load supplied NTA boundaries; retain this layer in its original CRS and attributes.
nta_src=gpd.read_file(NTA_SRC,layer='nta_brooklyn',fid_as_index=True)
nta_src=nta_src.rename_axis('source_fid').reset_index()
if len(nta_src)!=69 or nta_src.crs is None or str(nta_src.crs).upper() not in ('EPSG:4326','OGC:CRS84'):
    raise ValueError('Unexpected NTA layer features or declared CRS.')
if not nta_src.geometry.is_valid.all():
    raise ValueError('Invalid source NTA polygon geometry.')
nta_work=nta_src.to_crs('EPSG:2263')
valid_idx=fac.index[fac.geometry.notna()]
joined=gpd.sjoin(fac.loc[valid_idx,['uid','nta2020','geometry']],
                 nta_work[['nta2020','ntaname','geometry']],
                 how='left',predicate='within')
if joined.index.duplicated().any():
    raise ValueError('A point matched multiple NTA polygons; resolve ambiguity before output.')
assigned_code=joined['nta2020_right']
assigned_name=joined['ntaname']
fac['nta2020_spatial']=None
fac['ntaname_spatial']=None
fac['nta_join_status']='no_source_geometry'
for idx in joined.index:
    code=assigned_code.loc[idx]
    name=assigned_name.loc[idx]
    if pd.notna(code):
        fac.at[idx,'nta2020_spatial']=str(code)
        fac.at[idx,'ntaname_spatial']=str(name) if pd.notna(name) else None
        src=fac.at[idx,'nta2020']
        if src is None or pd.isna(src):
            fac.at[idx,'nta_join_status']='matched_source_code_missing'
        elif str(src)==str(code):
            fac.at[idx,'nta_join_status']='same_as_source'
        else:
            fac.at[idx,'nta_join_status']='different_from_source'
    else:
        fac.at[idx,'nta_join_status']='no_polygon_match'

# Create GeoPackage in staging and publish only after successful writes.
stage=OUT/'brooklyn_facilities.staging.gpkg'
if stage.exists(): stage.unlink()
fac.to_file(stage,layer='facilities_bk',driver='GPKG',index=False,engine='pyogrio')
# Preserve source polygon attributes and original package row key as source_fid;
# GeoPackage creates a new internal primary key for the output layer.
nta_export=nta_src.copy()
nta_export.to_file(stage,layer='nta2020_bk_source',driver='GPKG',mode='a',index=False,engine='pyogrio')
# Independently reopen before replacing any prior deliverable.
fac_rb=gpd.read_file(stage,layer='facilities_bk')
nta_rb=gpd.read_file(stage,layer='nta2020_bk_source')
if len(fac_rb)!=len(fac) or fac_rb['uid'].isna().any() or fac_rb['uid'].duplicated().any():
    raise ValueError('GeoPackage facility read-back row/key check failed.')
if fac_rb.geometry.notna().sum()!=9882 or len(nta_rb)!=69:
    raise ValueError('GeoPackage geometry or NTA read-back count check failed.')
if str(fac_rb.crs).upper()!='EPSG:2263' or str(nta_rb.crs).upper()!='EPSG:4326':
    raise ValueError(f'Unexpected read-back CRS: {fac_rb.crs}, {nta_rb.crs}')
if not fac_rb.geometry.dropna().geom_type.eq('Point').all():
    raise ValueError('Non-point geometry found in facility layer.')
# Compare the reopened product to the pre-write objects keyed by their record IDs.
fa=fac.set_index('uid').sort_index(); fb=fac_rb.set_index('uid').sort_index()
facility_attrs_exact=all(series_exact(fa[c],fb[c]) for c in fa.columns if c!='geometry')
facility_geom_exact=all((ga is None and gb is None) or (ga is not None and gb is not None and ga.equals_exact(gb,0))
                        for ga,gb in zip(fa.geometry,fb.geometry))
na=nta_export.set_index('source_fid').sort_index(); nb=nta_rb.set_index('source_fid').sort_index()
nta_attrs_exact=(na.index.equals(nb.index) and all(series_exact(na[c],nb[c]) for c in na.columns if c!='geometry'))
nta_geom_exact=(na.index.equals(nb.index) and all(ga.equals_exact(gb,0) for ga,gb in zip(na.geometry,nb.geometry)))
readback_checks={'facility_source_attribute_values_exact':bool(facility_attrs_exact),
                 'facility_geometry_values_exact':bool(facility_geom_exact),
                 'nta_source_attributes_exact_by_source_fid':bool(nta_attrs_exact),
                 'nta_geometry_exact_by_source_fid':bool(nta_geom_exact)}
if not all(readback_checks.values()):
    raise ValueError(f'GeoPackage read-back semantic comparison failed: {readback_checks}')
os.replace(stage,GPKG)

# Convenience flat table: same fields plus explicit WKT geometry in layer CRS.
flat=pd.DataFrame(fac.drop(columns='geometry'))
flat['geometry_wkt_2263']=[None if g is None else to_wkt(g,rounding_precision=-1,trim=True) for g in fac.geometry]
flat.to_csv(CSV,index=False,encoding='utf-8',lineterminator='\n')
review_cols=['uid','facname','address','boro','nta2020','nta2020_spatial','ntaname_spatial','nta_join_status','longitude','latitude','xcoord','ycoord']
review=fac.loc[fac['nta_join_status'].ne('same_as_source'),review_cols].copy()
review.to_csv(REVIEW,index=False,encoding='utf-8',lineterminator='\n')

# Source manifest and quantitative quality report.
manifest={
  'generated_utc_date':datetime.date.today().isoformat(),
  'source_files':[
    {'file':FAC_SRC.name,'bytes':FAC_SRC.stat().st_size,'sha256':sha256(FAC_SRC),
     'records':int(len(raw)),'fields':int(raw.shape[1]),'dataset_level_date/version/license':'not present in supplied file/metadata'},
    {'file':NTA_SRC.name,'bytes':NTA_SRC.stat().st_size,'sha256':sha256(NTA_SRC),
     'layer':'nta_brooklyn','features':int(len(nta_src)),'crs':str(nta_src.crs),
     'dataset_level_publication_date/license':'not present in supplied file/metadata; feature-level :version, :created_at and :updated_at fields retained'}],
  'outputs':{'geopackage':GPKG.name,'flat_csv':CSV.name,'review_csv':REVIEW.name},
  'processing_script':'build_brooklyn_facilities.py'
}
(OUT/'source_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')

# Summaries for reproducible QC.
join_stat=value_counts(fac['nta_join_status'])
assigned=fac['nta2020_spatial'].notna()
mis=assigned & fac['nta2020'].notna() & fac['nta2020_spatial'].ne(fac['nta2020'])
within_count=int(assigned.sum())
qc={
  'built_date':datetime.date.today().isoformat(),
  'facility_input_rows':int(len(raw)),
  'facility_output_rows_gpkg':int(len(fac_rb)),
  'facility_output_rows_csv':int(len(pd.read_csv(CSV,low_memory=False))),
  'review_csv_rows':int(len(review)),
  'uid_null_count':int(fac['uid'].isna().sum()),'uid_duplicate_count':int(fac['uid'].duplicated().sum()),
  'source_borough_counts':value_counts(raw['boro']),
  'source_borocode_counts':value_counts(raw['borocode']),
  'geometry':{'declared_crs':'EPSG:2263','geometry_type':'POINT with nullable geometry',
      'source_wkt_point_count':int(fac.geometry.notna().sum()),'null_geometry_count':int(fac.geometry.isna().sum()),
      'all_source_null_geometry_rows_have_zero_xy_and_lonlat':bool(((fac.geometry.isna()) & fac.xcoord.eq(0) & fac.ycoord.eq(0) & fac.longitude.eq(0) & fac.latitude.eq(0)).sum()==fac.geometry.isna().sum()),
      'non_null_geometry_valid':bool(fac.geometry.dropna().is_valid.all()),
      'coordinate_validation':{'method':'EPSG:2263 -> EPSG:4326 compared with supplied lon/lat for every non-null WKT point; WKT compared with comma-stripped source x/y.', 'max_abs_longitude_difference_degrees':max_lon_resid,'max_abs_latitude_difference_degrees':max_lat_resid,'max_abs_xy_difference_feet':max_xy_resid,'tolerances':{'lon_lat_degrees':2e-10,'xy_feet':3e-5}}},
  'nta_overlay':{'source_layer':'nta2020_bk_source','source_feature_count':int(len(nta_src)),
      'source_crs':str(nta_src.crs),'predicate':'point within polygon (strict); each source point matched at most one polygon',
      'source_polygon_validity':bool(nta_src.geometry.is_valid.all()),'matched_point_count':within_count,
      'unmatched_point_count':int(fac.geometry.notna().sum()-within_count),
      'source_vs_overlay_mismatch_count':int(mis.sum()),'join_status_counts':join_stat,
      'mismatch_pairs':{f'{a}|{b}':int(n) for (a,b),n in fac.loc[mis,['nta2020','nta2020_spatial']].value_counts().items()}},
  'source_missingness_top15':{str(k):int(v) for k,v in raw.isna().sum().sort_values(ascending=False).head(15).items()},
  'identifier_normalization':'Code/identifier fields are stored as text; comma group separators removed and integral numeric values rendered without .0. Source 0 values remain 0; source nulls remain null.',
  'readback':{'facility_crs':str(fac_rb.crs),'nta_crs':str(nta_rb.crs),
      'facility_uid_set_matches_input':bool(set(fac_rb.uid)==set(fac.uid)),
      'facility_output_schema_fields':fac_rb.columns.tolist(),'nta_output_count_matches_input':bool(len(nta_rb)==len(nta_src)),**readback_checks}
}
(OUT/'quality_report.json').write_text(json.dumps(qc,indent=2)+'\n',encoding='utf-8')

# Field dictionary: avoid inventing definitions absent from supplied metadata.
source_descriptions={
'uid':'Source record identifier; unique and non-null within this supplied file. Cross-release stability is unknown.',
'facname':'Facility name as supplied.', 'addressnum':'Address number/range as supplied (includes mixed numeric and alphanumeric values); stored as text.',
'streetname':'Street name as supplied.','address':'Address text as supplied.','city':'City as supplied.',
'boro':'Borough label as supplied.','borocode':'Borough code; stored as text.','zipcode':'ZIP/postal code; stored as text.',
'latitude':'Source latitude in decimal degrees; retained as supplied.','longitude':'Source longitude in decimal degrees; retained as supplied.',
'xcoord':'Source projected X coordinate; comma grouping removed and stored as numeric.',
'ycoord':'Source projected Y coordinate; comma grouping removed and stored as numeric.',
'bin':'Building Identification Number (field label inferred from name); stored as text, grouping commas removed; 0 retained.',
'bbl':'Borough-Block-Lot identifier (field label inferred from name); stored as text, grouping commas removed; 0 retained.',
'cd':'Community district code; stored as text.','council':'Council district code; stored as text.',
'ct2010':'2010 census tract field; stored as text.','ct2020':'2020 census tract field; stored as text.',
'nta2010':'Source 2010 NTA code; stored as text.','nta2020':'Source 2020 NTA code; stored as text; not overwritten by spatial overlay.',
'facgroup':'Facility group classification as supplied.','facsubgrp':'Facility subgroup classification as supplied.',
'factype':'Facility type classification as supplied.','capacity':'Capacity value as supplied; zero retained as zero; units/meaning not provided.',
'captype':'Capacity type label as supplied.','optype':'Operator type as supplied.','opname':'Operator name as supplied.',
'opabbrev':'Operator abbreviation as supplied.','overlevel':'Oversight level as supplied.','overagency':'Oversight agency as supplied.',
'overabbrev':'Oversight agency abbreviation as supplied.','datasource':'Source-system/source-dataset label as supplied.',
'facdomain':'Facility domain classification as supplied.','schooldist':'School district code; stored as text.',
'policeprct':'Police precinct code; stored as text.','servarea':'Service-area label as supplied.',
'nta2020_spatial':'Derived NTA2020 code from strict point-within supplied NTA polygon; null when no point or no polygon match.',
'ntaname_spatial':'Name from matched supplied NTA polygon; null when no match.',
'nta_join_status':'Comparison/status of derived overlay against source nta2020; categories documented in README.',
'geometry':'GeoPackage geometry column: source point WKT interpreted as EPSG:2263; null for 148 source records with absent WKT.'}
dict_rows=[]
for c in fac.columns:
    if c=='geometry': typ='POINT (nullable)'; desc=source_descriptions['geometry']
    elif c in CODE_FIELDS or c in TEXT_FIELDS or c in ['nta2020_spatial','ntaname_spatial','nta_join_status']: typ='TEXT'; desc=source_descriptions.get(c,'Source text attribute retained as supplied.')
    elif c=='capacity': typ='INTEGER'; desc=source_descriptions[c]
    else: typ='REAL'; desc=source_descriptions.get(c,'Source numeric attribute retained as supplied.')
    dict_rows.append({'layer':'facilities_bk','field':'geom' if c=='geometry' else c,'storage_type':typ,'description_or_handling':('GeoPackage physical geometry column `geom` (exposed as active geometry `geometry` by GeoPandas); source Point WKT in EPSG:2263, null for 148 records.' if c=='geometry' else desc)})
for c in nta_src.columns:
    if c=='geometry': typ='MULTIPOLYGON'; desc='Source NTA boundary geometry retained in source CRS EPSG:4326.'
    elif c=='source_fid': typ='INTEGER'; desc='Original input GeoPackage feature row key copied as source_fid; technical row identifier, not asserted as real-world identity.'
    else:
        typ=str(nta_src[c].dtype).upper(); desc='Source polygon attribute retained as supplied; no source data dictionary accompanied the file.'
    dict_rows.append({'layer':'nta2020_bk_source','field':'geom' if c=='geometry' else c,'storage_type':typ,'description_or_handling':('GeoPackage physical geometry column `geom`; supplied NTA boundaries retained in EPSG:4326.' if c=='geometry' else desc)})
dict_rows.append({'layer':'brooklyn_facilities_analysis.csv','field':'geometry_wkt_2263','storage_type':'TEXT (WKT)','description_or_handling':'Flat-file duplicate of the GeoPackage facility geometry, EPSG:2263; empty for null geometry.'})
pd.DataFrame(dict_rows).to_csv(OUT/'field_dictionary.csv',index=False,encoding='utf-8',lineterminator='\n')

metadata={
  'title':'Brooklyn facilities analysis dataset', 'created_date':datetime.date.today().isoformat(),
  'data_model':{'facilities_bk':'one row per source facilities CSV record; uid is record key, not an asserted physical-site identity',
                'nta2020_bk_source':'the supplied NTA boundary features; source identifiers/attributes retained'},
  'spatial_reference':{'facilities_bk':'EPSG:2263 (NAD83 / New York Long Island, US survey feet)','nta2020_bk_source':str(nta_src.crs)},
  'temporal_extent':'Not provided in supplied source files; dataset vintage is unknown.',
  'source_files':[FAC_SRC.name,NTA_SRC.name],
  'transforms':['Parsed supplied facility WKT into nullable Point geometry; no geometry fabricated for zero-coordinate rows.',
                'Normalized identifier/code values to text (removed thousands separators and terminal .0 for integral numeric values); source zeros retained.',
                'Derived nta2020_spatial and ntaname_spatial via strict point-within-polygon against the supplied 2020 NTA polygons after reprojection to EPSG:2263; source nta2020 retained separately.'],
  'lineage':'See source_manifest.json, build_brooklyn_facilities.py, and quality_report.json.'}
(OUT/'metadata.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf-8')

readme = """# Brooklyn facilities analysis dataset

## Deliverables
- `brooklyn_facilities.gpkg` — primary spatial package. Layers: `facilities_bk` (facility records, EPSG:2263) and `nta2020_bk_source` (supplied boundaries, retained in EPSG:4326).
- `brooklyn_facilities_analysis.csv` — flat UTF-8 table with normalized attributes and `geometry_wkt_2263` for the point geometry. CSV has no enforced types; use `field_dictionary.csv` when importing (or use the GeoPackage for typed fields).
- `brooklyn_facilities_review.csv` — records needing attention due to missing geometry, no supplied NTA match, or a source/overlay NTA-code disagreement.
- `field_dictionary.csv` — field names, storage types, and handling notes.
- `metadata.json` — concise model, spatial reference, temporal limitation, and lineage.
- `source_manifest.json` — input file sizes and SHA-256 checksums.
- `quality_report.json` — measured counts and QC results.
- `build_brooklyn_facilities.py` — repeatable build script (reads inputs from `AGENT_DATA_DIR`, writes to `AGENT_WORKSPACE`).

## Data model and support
Each row in `facilities_bk` is one source CSV record (10,030 rows). `uid` is unique and non-null in this supplied snapshot, but its stability across versions is not established. Records are not deduplicated: multiple source records can describe the same place or share a coordinate. Geometry is a recorded point, not a site footprint. The NTA layer contains 69 supplied polygon features; the input GeoPackage row key is retained as `source_fid` (the output GeoPackage also has its own internal FID). No dataset-level publication date/vintage, license, or full field definitions were supplied. The NTA file's feature-level `:version`, `:created_at`, and `:updated_at` attributes are retained; they are not interpreted as the layer's publication date.

## Coordinate reference systems
Facility WKT points are stored in **EPSG:2263 — NAD83 / New York Long Island, US survey feet**. This assignment was tested: for all 9,882 non-null WKT points, an EPSG:2263-to-EPSG:4326 transformation agrees with the supplied longitude/latitude to within 1.1×10⁻¹⁰ degrees maximum. The source x/y text columns are rounded; their greatest difference from WKT coordinates is about 2×10⁻⁵ feet. NTA source polygons are retained in their declared **EPSG:4326** CRS. Each GeoPackage layer has its own CRS.

## Processing and interpretation
- All 10,030 source rows and all unique `uid` values are retained. Input files are unchanged.
- Source WKT is parsed as Point geometry. **148 records have null source WKT** and have 0 in source x/y and latitude/longitude. Their geometry remains null; these zeros are preserved as source attribute values and are not made into points at (0,0).
- `addressnum` remains text because the source includes address ranges and alphanumeric values. Coordinate fields are numeric; code/identifier fields (`zipcode`, `borocode`, `bin`, `bbl`, `cd`, `council`, `ct2010`, `ct2020`, `nta2010`, `nta2020`, `schooldist`, `policeprct`) are text. Thousands separators are removed, integral numeric codes are written without a trailing `.0`, and zeros remain zeros. Original source files and checksums are retained in the manifest for traceability.
- `nta2020` remains the source-supplied attribute. `nta2020_spatial` and `ntaname_spatial` are separate derived fields from a **strict point-within-polygon** join against the supplied 2020 NTA polygons, after reprojection of polygons to EPSG:2263. Each point matched at most one polygon. The result is 9,835 matches and 47 valid points with no match in supplied polygon coverage. Of the matches, 3 differ from the source `nta2020` code (all source `BK0902`, overlay `BK5591` / Prospect Park). Do not treat the overlay as an unquestioned correction; reconcile against authoritative current source documentation for the intended use.
- `nta_join_status` values: `same_as_source`, `different_from_source`, `matched_source_code_missing`, `no_polygon_match`, `no_source_geometry`.
- Capacity is retained as supplied; a value of zero is not changed to null. The meaning/units of capacity and other domain fields are not documented in the inputs.

## Quality checks performed
- Source row count, unique/non-null `uid`, borough labels/codes, schema and source missingness inspected.
- Facility geometry parsed and checked as valid Points; null geometries retained.
- Coordinate reference checked against all supplied lon/lat pairs.
- Non-standard NTA/location records are listed in `brooklyn_facilities_review.csv` for targeted follow-up.
- NTA input count, CRS, and polygon validity checked; spatial join cardinality and source-code agreement measured.
- GeoPackage was reopened from disk and row counts, UID integrity, all retained facility attributes and geometries, source NTA attributes/geometries keyed by source_fid, geometry counts/types, and per-layer CRS checked. CSV was reopened and row count checked. Detailed results are in `quality_report.json`.

## Limitations and fitness
These files are analysis-ready in the sense of typed, queryable attributes, explicit spatial reference, usable point geometry where supplied, an auditable boundary overlay, and documented lineage. They are not certified complete, authoritative, current, or positionally accurate. Source freshness, attribute semantics, licensing, update rules, and real-world entity identity are unknown. The 148 missing locations and 47 points outside the supplied NTA polygon coverage remain unresolved; no geocoding or identity merging was attempted.
"""
(OUT/'README_brooklyn_facilities.md').write_text(readme,encoding='utf-8')

# Processing versions and script checksum.
script_path=OUT/'build_brooklyn_facilities.py'
run={
  'build_date':datetime.date.today().isoformat(),
  'python':platform.python_version(),
  'libraries':{m:importlib.metadata.version(m) for m in ['pandas','geopandas','shapely','pyproj','pyogrio']},
  'script_sha256':sha256(script_path) if script_path.exists() else None,
  'software_note':'See reproducible build script. CRS transforms used PROJ through pyproj/GeoPandas.'
}
(OUT/'processing_run.json').write_text(json.dumps(run,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'gpkg':str(GPKG),'csv':str(CSV),'rows':len(fac),'geometry':int(fac.geometry.notna().sum()),'join_status':join_stat},indent=2))
